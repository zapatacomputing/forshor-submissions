"""The time budget of the jobs that verify or publish. One deadline per job: the job's start plus its `timeout-minutes` minus a reserve for reporting, exported as
JOB_DEADLINE_EPOCH. Every cap handed to Lean work is taken from what is left of it. The shipped text of the budget steps is extracted from the workflows and executed
with bash (stub `date`), so what is tested is what runs; plus text checks over every workflow: no step limit outlives its job, and a job that runs the verifier or
the publisher records the deadline."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import textwrap
import time
import unittest

ROOT = Path(__file__).resolve().parents[2]
WORKFLOW_DIR = ROOT / ".github/workflows"
WORKFLOW = (WORKFLOW_DIR / "table-generation-submission.yml").read_text(encoding="utf-8")
PUBLISH = (WORKFLOW_DIR / "publish-results.yml").read_text(encoding="utf-8")
NOW = 1_800_000_000
JOB_LIMIT = 5400
RESERVE = 420
DEADLINE_OFFSET = JOB_LIMIT - RESERVE


def step_block(text, name):
    """The text of one step of a job, from its `- name:` line to the next step."""
    match = re.search(rf"(?ms)^ {{6}}- name: {re.escape(name)}\n(.*?)(?=^ {{6}}(?:- |# )|\Z)", text)
    assert match, name
    return match.group(1)


def run_text(text, name):
    block = step_block(text, name)
    single = re.search(r"(?m)^ +run: (?!\|)(.+)$", block)
    if single:
        return single.group(1) + "\n"
    match = re.search(r"(?m)^( +)run: \|\n((?:\1 +.*\n|\n)+)", block)
    assert match, name
    return textwrap.dedent(match.group(2))


def stub_date(directory, now):
    (directory / "bin").mkdir(exist_ok=True)
    date = directory / "bin/date"
    date.write_text(f'#!/bin/bash\n[ "$1" = "+%s" ] && echo {now} || exec /bin/date "$@"\n')
    date.chmod(0o755)
    return str(directory / "bin")


def bash(script, env, cwd=None):
    """Run a step as GitHub does (`bash -e -o pipefail`)."""
    return subprocess.run(["bash", "-e", "-o", "pipefail", "-c", script], env=env, cwd=cwd, capture_output=True, text=True)


def execute(elapsed):
    """The first step with the clock at NOW - elapsed, then the budget step with the clock at NOW: the step outputs."""
    with tempfile.TemporaryDirectory() as directory:
        directory = Path(directory)
        env_file, output = directory / "env", directory / "output"
        env_file.write_text("")
        output.write_text("")
        base = {"GITHUB_ENV": str(env_file), "GITHUB_OUTPUT": str(output)}
        first = bash(run_text(WORKFLOW, "Record the job start"), {**base, "PATH": f"{stub_date(directory, NOW - elapsed)}:{os.environ['PATH']}"})
        assert first.returncode == 0, first.stderr
        recorded = dict(line.split("=", 1) for line in env_file.read_text().split())
        second = bash(run_text(WORKFLOW, "Compute the Lean budget"), {**base, **recorded, "PATH": f"{stub_date(directory, NOW)}:{os.environ['PATH']}"})
        assert second.returncode == 0, second.stderr
        return dict(line.split("=", 1) for line in output.read_text().split()), recorded


class BudgetStepTests(unittest.TestCase):
    def budget(self, elapsed):
        return execute(elapsed)[0]

    def test_the_first_step_exports_the_start_and_the_deadline(self):
        _, recorded = execute(0)
        self.assertEqual(recorded, {"JOB_STARTED_AT": str(NOW), "JOB_DEADLINE_EPOCH": str(NOW + DEADLINE_OFFSET)})

    def test_early_in_the_job_the_budget_is_the_full_stage(self):
        full = {"stage": "2400", "mirror": "600", "expired": "false"}
        self.assertEqual(self.budget(0), full)
        self.assertEqual(self.budget(900), full)
        # The admission wait is up to 1500 s (WAIT_POLLS in scripts/ci/submission_admission.js); with setup it still leaves the whole stage budget.
        self.assertEqual(self.budget(1500 + 260), full)

    def test_the_budget_is_what_is_left_until_the_deadline(self):
        self.assertEqual(self.budget(2580), {"stage": "2400", "mirror": "600", "expired": "false"})   # exactly the boundary: 5400 - 2580 - 420
        self.assertEqual(self.budget(2581), {"stage": "2399", "mirror": "600", "expired": "false"})
        self.assertEqual(self.budget(4000), {"stage": "980", "mirror": "600", "expired": "false"})
        self.assertEqual(self.budget(600 + 2397), {"stage": "1983", "mirror": "600", "expired": "false"})   # a cold environment build after a long admission wait

    def test_a_source_that_names_the_hybrid_gets_the_larger_stage_still_bounded_by_the_deadline(self):
        for elapsed, expected in ((0, "4200"), (780, "4200"), (781, "4199"), (2000, "2980"), (4000, "980")):
            with tempfile.TemporaryDirectory() as directory:
                directory = Path(directory)
                (directory / "submission/TableGeneration/Submission").mkdir(parents=True)
                (directory / "submission/TableGeneration/Submission/Policy.lean").write_text("def submittedComparator : Shor.ComparatorChoice := .hrsPPHybrid\n")
                env_file, output = directory / "env", directory / "output"
                env_file.write_text("")
                output.write_text("")
                base = {"GITHUB_ENV": str(env_file), "GITHUB_OUTPUT": str(output)}
                bash(run_text(WORKFLOW, "Record the job start"), {**base, "PATH": f"{stub_date(directory, NOW - elapsed)}:{os.environ['PATH']}"})
                recorded = dict(line.split("=", 1) for line in env_file.read_text().split())
                second = bash(run_text(WORKFLOW, "Compute the Lean budget"), {**base, **recorded, "PATH": f"{stub_date(directory, NOW)}:{os.environ['PATH']}"}, cwd=directory)
                self.assertEqual(second.returncode, 0, second.stderr)
                self.assertEqual(dict(line.split("=", 1) for line in output.read_text().split())["stage"], expected, elapsed)

    def test_the_mirror_never_exceeds_the_stage(self):
        self.assertEqual(self.budget(4700), {"stage": "280", "mirror": "280", "expired": "false"})
        self.assertEqual(self.budget(4860), {"stage": "120", "mirror": "120", "expired": "false"})

    def test_with_under_the_minimum_left_no_cap_outlives_the_deadline(self):
        for elapsed in (4861, 4980, 5300, 9999):
            self.assertEqual(self.budget(elapsed), {"stage": "0", "mirror": "0", "expired": "true"}, elapsed)

    def test_a_missing_deadline_is_an_error_not_a_free_budget(self):
        with tempfile.TemporaryDirectory() as directory:
            result = bash(run_text(WORKFLOW, "Compute the Lean budget"), {"PATH": os.environ["PATH"], "GITHUB_OUTPUT": str(Path(directory) / "out")})
        self.assertNotEqual(result.returncode, 0)


STOP_SENTENCE = re.search(r'(?m)^NOT_A_VERDICT = "(.*)"', (ROOT / "scripts/policy_verifier.py").read_text(encoding="utf-8")).group(1)


class VerifierStepTests(unittest.TestCase):
    """The "Run verifier" step with a stub in place of scripts/verifier.py: what it writes when the deadline stops the run, and that it never hides a real exit."""

    def run_step(self, stub, deadline_offset, expired="false"):
        with tempfile.TemporaryDirectory() as directory:
            directory = Path(directory)
            (directory / "submission").mkdir()
            script = directory / "verifier.py"
            script.write_text(textwrap.dedent(stub))
            text = run_text(WORKFLOW, "Run verifier").replace("../verifier/scripts/verifier.py", str(script))
            env = {"PATH": os.environ["PATH"], "BUDGET_EXPIRED": expired, "JOB_DEADLINE_EPOCH": str(int(time.time()) + deadline_offset)}
            started = time.monotonic()
            result = bash(text, env, cwd=directory / "submission")
            artifacts = directory / "submission/artifacts"
            files = {path.name: path.read_text() for path in artifacts.glob("*")} if artifacts.is_dir() else {}
            if (directory / "submission/child.pid").is_file():
                files["child.pid"] = (directory / "submission/child.pid").read_text()
            return result, files, time.monotonic() - started

    def test_a_run_that_never_started_for_lack_of_time_stops_as_a_time_limit_without_running_the_verifier(self):
        result, files, _ = self.run_step("raise SystemExit('the verifier must not run')\n", 0, expired="true")
        self.assertEqual(result.returncode, 1)
        self.assertNotIn("must not run", result.stderr)
        stop = json.loads(files["table-generation-submission-result.json"])
        self.assertEqual((stop["status"], stop["phase"]), ("failure", "full"))
        self.assertEqual(stop["checks"], [{"name": "timeout", "status": "failure", "details": STOP_SENTENCE + "time limit reached: the job ran out of time before the checks finished."}])
        self.assertIn("Stopped: time limit reached.", files["table-generation-summary.md"])
        self.assertIn("This is not a verdict on your policy.", files["table-generation-summary.md"])
        self.assertIn("::error::Stopped: time limit reached. This is not a verdict on your policy.", result.stdout)

    def test_the_verifier_sentence_in_the_stop_result_is_the_one_the_verifier_uses(self):
        self.assertTrue(STOP_SENTENCE.startswith("the verification could not complete"), STOP_SENTENCE)
        self.assertTrue(STOP_SENTENCE.endswith(": "), STOP_SENTENCE)
        self.assertIn(STOP_SENTENCE.replace("\\", ""), WORKFLOW)

    @unittest.skipUnless(shutil.which("timeout"), "coreutils timeout is needed (the hosted runner has it)")
    def test_a_verifier_still_running_past_the_deadline_is_killed_with_its_children_and_replaced_by_the_time_stop(self):
        # 178 s past the deadline leaves the 2 s of the 180 s grace; the stub has left a preflight result and then hangs, as a stuck Lean would.
        stub = """
            import json, os, subprocess, sys, time
            os.makedirs('artifacts', exist_ok=True)
            json.dump({'kind': 'policy', 'phase': 'preflight', 'status': 'success', 'checks': [], 'metadata': {'run_id': '7'}}, open('artifacts/table-generation-submission-result.json', 'w'))
            child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(60)'])
            open('child.pid', 'w').write(str(child.pid))
            time.sleep(60)
            """
        result, files, seconds = self.run_step(stub, -178)
        self.assertLess(seconds, 30)
        stop = json.loads(files["table-generation-submission-result.json"])
        self.assertEqual((stop["status"], stop["phase"], stop["checks"][0]["name"]), ("failure", "full", "timeout"))
        self.assertEqual(stop["metadata"], {"run_id": "7"})          # what the run already recorded is kept
        time.sleep(0.5)
        with self.assertRaises(ProcessLookupError):                   # the child the verifier started is gone too
            os.kill(int(files["child.pid"]), 0)
        self.assertNotEqual(result.returncode, 0)

    def test_a_real_exit_of_the_verifier_is_passed_on_and_its_own_result_is_kept(self):
        stub = """
            import json, os, sys
            os.makedirs('artifacts', exist_ok=True)
            json.dump({'phase': 'full', 'status': 'failure', 'checks': [{'name': 'policy', 'status': 'failure', 'details': 'x'}]}, open('artifacts/table-generation-submission-result.json', 'w'))
            sys.exit(3)
            """
        result, files, _ = self.run_step(stub, 3000)
        self.assertEqual(result.returncode, 3)
        self.assertEqual(json.loads(files["table-generation-submission-result.json"])["checks"][0]["name"], "policy")
        self.assertNotIn("Stopped: time limit", result.stdout)

    def test_a_verifier_that_finishes_inside_the_deadline_passes(self):
        result, files, _ = self.run_step("print('ok')\n", 3000)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(files, {})


def jobs(text):
    """{job id: (job text, job limit in minutes or None)} from the text of a workflow file."""
    section = text.split("\njobs:\n", 1)[1]
    found = {}
    for match in re.finditer(r"(?ms)^  ([\w-]+):\n(.*?)(?=^  [\w-]+:\n|\Z)", section):
        limit = re.search(r"(?m)^    timeout-minutes: (\d+)", match.group(2))
        found[match.group(1)] = (match.group(2), int(limit.group(1)) if limit else None)
    return found


def step_limits(job_text):
    return [(re.search(r"- name: (.+)", chunk).group(1), int(limit.group(1)))
            for chunk in re.split(r"(?m)^(?=      - )", job_text)
            if (limit := re.search(r"(?m)^        timeout-minutes: (\d+)", chunk))]


class WorkflowTextTests(unittest.TestCase):
    def workflows(self):
        return {path.name: path.read_text(encoding="utf-8") for path in sorted(WORKFLOW_DIR.glob("*.yml"))}

    def test_the_job_start_is_the_first_step_and_precedes_the_admission_wait(self):
        names = re.findall(r"(?m)^      - name: (.+)$", WORKFLOW)
        self.assertEqual(names[0], "Record the job start")
        text = run_text(WORKFLOW, "Record the job start")
        self.assertIn("JOB_STARTED_AT=$started", text)
        self.assertIn("JOB_DEADLINE_EPOCH=$(( started + LIMIT - RESERVE ))", text)
        self.assertEqual(text.count('>> "$GITHUB_ENV"'), 2)
        self.assertLess(names.index("Record the job start"), names.index("Check submission quota before setup"))

    def test_the_deadline_is_the_job_limit_minus_the_reserve(self):
        verify = jobs(WORKFLOW)["verify"]
        self.assertEqual(verify[1] * 60, JOB_LIMIT)
        text = run_text(WORKFLOW, "Record the job start")
        self.assertEqual(int(re.search(r"(?m)^LIMIT=(\d+)$", text).group(1)), verify[1] * 60)
        self.assertEqual(int(re.search(r"(?m)^RESERVE=(\d+)$", text).group(1)), RESERVE)

    def test_the_lean_budget_comes_from_the_deadline_alone(self):
        step = run_text(WORKFLOW, "Compute the Lean budget")
        self.assertIn("left=$(( JOB_DEADLINE_EPOCH - now ))", step)
        self.assertNotRegex(step, r"\b5400\b|\b420\b|JOB_STARTED_AT")      # no second copy of the job limit or the reserve
        self.assertIn("id: budget", step_block(WORKFLOW, "Compute the Lean budget"))
        self.assertLess(WORKFLOW.index("name: Compute the Lean budget"), WORKFLOW.index("name: Run verifier\n"))

    def test_the_verifier_takes_both_budgets_from_the_step_with_the_usual_defaults(self):
        block = step_block(WORKFLOW, "Run verifier")
        self.assertIn("POLICY_STAGE_TIMEOUT: ${{ steps.budget.outputs.stage || '2400' }}", block)
        self.assertIn("POLICY_MIRROR_TIMEOUT: ${{ steps.budget.outputs.mirror || '600' }}", block)
        self.assertIn("BUDGET_EXPIRED: ${{ steps.budget.outputs.expired }}", block)
        self.assertNotRegex(WORKFLOW, r"POLICY_STAGE_TIMEOUT: '2400'")
        self.assertNotIn("steps.reuse", step_block(WORKFLOW, "Compute the Lean budget"))

    def test_the_verifier_runs_under_a_cap_that_ends_inside_the_job_and_the_reporting_steps_always_run(self):
        text = run_text(WORKFLOW, "Run verifier")
        self.assertIn("hard=$(( JOB_DEADLINE_EPOCH - $(date +%s) + 180 ))", text)
        self.assertIn('timeout --kill-after=20 "$hard"', text)
        # grace + kill delay must fit in the reserve with room left for the reporting steps
        self.assertLessEqual(180 + 20 + 120, RESERVE)
        for name in ("Collect compact policy diagnostics", "Upload verification artifacts", "Show verification outcome"):
            self.assertIn("if: always()", step_block(WORKFLOW, name), name)

    def test_no_step_limit_outlives_its_job_less_the_reporting_reserve(self):
        for name, text in self.workflows().items():
            for job, (body, limit) in jobs(text).items():
                for step, minutes in step_limits(body):
                    self.assertIsNotNone(limit, f"{name} {job}: a step limit needs a job limit")
                    self.assertLessEqual(minutes * 60, limit * 60 - RESERVE, f"{name} {job}: step `{step}` can outlive the job less its reporting reserve")

    def test_a_workflow_that_runs_the_verifier_or_the_publisher_records_the_deadline_and_has_a_job_limit(self):
        runs = re.compile(r"(?m)^\s+(?:run: .*|timeout .*)(?:scripts/verifier\.py|publish_policy\.py|evaluation/publish\.py)|POLICY_STAGE_TIMEOUT")
        checked = []
        for name, text in self.workflows().items():
            body = re.sub(r"(?m)^\s*#.*$", "", text)
            if not runs.search(body):
                continue
            checked.append(name)
            self.assertIn("JOB_DEADLINE_EPOCH=$(( started + LIMIT - RESERVE ))", body, f"{name} runs verification or publication without a job deadline")
            for job, (job_body, limit) in jobs(text).items():
                if runs.search(re.sub(r"(?m)^\s*#.*$", "", job_body)):
                    self.assertIsNotNone(limit, f"{name} {job} has no time limit")
        self.assertEqual(checked, ["publish-results.yml", "table-generation-submission.yml"])

    def test_the_slow_publish_steps_are_capped_by_what_is_left_of_the_publish_job(self):
        publish = jobs(PUBLISH)["publish"]
        self.assertEqual(publish[1], 40)
        first = re.findall(r"(?m)^      - name: (.+)$", publish[0])[0]
        self.assertEqual(first, "Record the job start")
        start = run_text(publish[0], "Record the job start")
        self.assertIn("JOB_DEADLINE_EPOCH=$(( started + LIMIT - RESERVE ))", start)
        self.assertEqual(int(re.search(r"(?m)^LIMIT=(\d+)$", start).group(1)), publish[1] * 60)
        self.assertEqual(int(re.search(r"(?m)^RESERVE=(\d+)$", start).group(1)), 300)
        for name in ("Estimate and publish with conflict and transport recovery", "Revalidate, archive and publish the verified policy"):
            text = run_text(publish[0], name)
            self.assertIn('timeout --kill-after=20 "$(( JOB_DEADLINE_EPOCH - $(date +%s) ))"', text, name)


if __name__ == "__main__":
    unittest.main()
