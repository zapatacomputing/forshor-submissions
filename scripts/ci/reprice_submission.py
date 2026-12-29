#!/usr/bin/env python3
"""Operator re-price: publish one already published ForShor-Rust submission again, priced by main's verifier today.

A rule that came after a submission was published (the board's operand sizes, the error-budget pool) can change its price
without changing the policy. This job takes the submission's archived source from `submission-results`, verifies it again
with the pinned binary exactly as a new submission would be verified (`intake_rust.py --verify-only`), and builds its
publish request with the submission's own identity: the same head commit, pull request, verification run, evaluation key
and submission time (`intake_rust.publish_from`, run against a scratch copy of the archive, so nothing is archived or
pushed). It then sends that request to the publisher's `POST /v2/reprice`, which checks it with the code that checks a
new publication and points the submission's rows at a new panel revision. A source that today's verifier refuses is
reported and nothing changes. A dry run (the default) writes nothing and returns the prices before and after. Run from
`publish-results.yml` (workflow_dispatch on main).

Every archived submission can be re-priced: a native `Submission/policy.json` entry, and an entry archived from a
`Policy.lean` source before the ForShor-Rust epoch (it carries no `forshorRustVersion`; its exact archived `Policy.lean` is
verified through the same zero-Lean bridge a `--legacy-compat` submission uses). A submission that other published entries
build on (a PhaseProduct-board entry named by order-finding designs) is re-priced together with them: when the publisher
names dependents, each one is verified again and priced the same way, and the whole closure (the submission first, then its
dependents in the order they were named) is sent as one request (`cascade`), which the publisher checks and applies at once.

  REPRICE_SUBMISSION=<40-hex> REPRICE_REASON='<one line>' python3 -I scripts/ci/reprice_submission.py [--real]
  # PUBLISHER_URL, PUBLISHER_TOKEN, FORSHOR_RUST_BIN; the archive checked out at ./archive;
  # summary to GITHUB_STEP_SUMMARY, result to reprice-result.json
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from typing import Any, Callable, Dict, List, Optional, Tuple

REPO = Path(__file__).resolve().parents[2]
for sub in ("evaluation/rust_v2", "evaluation", "scripts/ci"):
    if str(REPO / sub) not in sys.path:
        sys.path.insert(0, str(REPO / sub))

from retire_submissions import call, parse_reason  # noqa: E402

HEX40 = re.compile(r"^[0-9a-f]{40}$")


class RepriceRefused(ValueError):
    """Nothing was sent to the publisher: the reason says why."""


def parse_id(text: str) -> str:
    value = (text or "").strip()
    if not HEX40.match(value):
        raise RepriceRefused("reprice_submission must be one full 40-hex submission id (the PR head commit)")
    return value


def finished_evaluation(state: Dict[str, Any], head_sha: str) -> Tuple[str, Dict[str, Any]]:
    """The one finished evaluation the live ledger records for this submission."""
    if head_sha not in state.get("submissionIds", []):
        raise RepriceRefused(f"not a currently published submission: {head_sha}")
    done = [(k, v) for k, v in (state.get("completedEvaluations") or {}).items() if v.get("headSha") == head_sha]
    if len(done) != 1:
        raise RepriceRefused(f"the ledger records {len(done)} finished evaluations for {head_sha}; a re-price needs exactly one")
    return done[0]


def archived(archive: Path, head_sha: str) -> Dict[str, Any]:
    """The archived entry, source, summary and stored verification of one ForShor-Rust submission."""
    from archive_policy import DIR, INDEX_PATH
    index = json.loads((archive / INDEX_PATH).read_text(encoding="utf-8"))
    entries = [p for p in index.get("policies", []) if p.get("policy_id") == head_sha]
    if len(entries) != 1:
        raise RepriceRefused(f"the archive holds {len(entries)} entries for {head_sha}")
    entry = entries[0]
    folder = archive / DIR / head_sha
    fmt = source_format(entry, folder)
    source_file = folder / ("Policy.lean" if fmt == "Policy.lean" else "Submission.policy.json")
    try:
        source = source_file.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        raise RepriceRefused(f"the archive holds no readable {source_file.name} for {head_sha}") from None
    if hashlib.sha256(source.encode("utf-8")).hexdigest() != entry.get("sha256"):
        raise RepriceRefused("the archived source does not match its index entry")
    summary_file = folder / "summary.tex"
    summary = summary_file.read_bytes() if summary_file.is_file() else None
    if (summary is None) != ("summarySha256" not in entry) or (
            summary is not None and hashlib.sha256(summary).hexdigest() != entry["summarySha256"]):
        raise RepriceRefused("the archived summary does not match its index entry")
    try:
        stored = json.loads((folder / "verification.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        stored = {}
    src = entry.get("source") or {}
    try:
        pull, login, run_id = int(src["pr_number"]), str(src["github_login"]), str(src["run_id"])
    except (KeyError, TypeError, ValueError):
        raise RepriceRefused("the archive entry does not name its pull request, author and verification run") from None
    return {"entry": entry, "format": fmt, "sourceFile": source_file, "summaryFile": summary_file if summary is not None else None,
            "stored": stored, "pull": pull, "login": login, "runId": run_id,
            # Native ForShor-Rust entries were published at their verification's time; an entry archived before the epoch was
            # published at a time the archive does not hold, so `submission_time` reads it from the ledger.
            "native": bool(entry.get("forshorRustVersion")),
            "createdAt": str(stored.get("createdAt") or src.get("created_at"))}


def source_format(entry: Dict[str, Any], folder: Path) -> str:
    """The archived source's format: the entry's own `sourceFormat`, or for an entry archived before ForShor-Rust (which
    records none) the file the archive holds (`Policy.lean`; a `Submission/policy.json` entry always records its format)."""
    fmt = entry.get("sourceFormat")
    if fmt in ("policy.json", "Policy.lean"):
        return fmt
    if fmt is not None:
        raise RepriceRefused(f"the archive entry names an unknown source format {fmt!r}")
    if (folder / "Policy.lean").is_file() and not (folder / "Submission.policy.json").is_file():
        return "Policy.lean"
    return "policy.json"


def submission_time(record: Dict[str, Any], state: Dict[str, Any], head_sha: str) -> str:
    """The time the ledger records for the submission: a re-price keeps it. The publisher reports it (`submittedAtOf` in
    `/v2/state`); without that, a native entry's verification time is the one it was published at."""
    reported = (state.get("submittedAtOf") or {}).get(head_sha)
    if isinstance(reported, str) and reported:
        return reported
    if record.get("native"):
        return record["createdAt"]
    raise RepriceRefused("the publisher does not report this submission's publication time (submittedAtOf in /v2/state), and the "
                         "archive of an entry published before the ForShor-Rust epoch does not hold it; a re-price keeps that time")


def verify_again(record: Dict[str, Any], binary: Path, work: Path, catalog: Optional[Path],
                 run: Callable[..., Any] = subprocess.run) -> Path:
    """Verify the archived source with today's main, as `scripts/rust_verifier.py` verifies a new submission."""
    receipt, result = work / "verification.json", work / "verify-result.json"
    cmd = [sys.executable, "-B", str(REPO / "evaluation/rust_v2/intake_rust.py"), "--verify-only", "--reprice",
           "--policy", str(record["sourceFile"]), "--login", record["login"], "--binary", str(binary),
           "--verification-out", str(receipt), "--out", str(result)]
    if record["format"] == "Policy.lean":
        cmd.append("--legacy-compat")
        if record.get("entry", {}).get("boards"):
            cmd += ["--boards-override", ",".join(record["entry"]["boards"])]
    if record["summaryFile"] is not None:
        cmd += ["--summary", str(record["summaryFile"])]
    if catalog is not None:
        cmd += ["--catalog", str(catalog)]
    with open(work / "verify.log", "w", encoding="utf-8") as log:
        run(cmd, cwd=str(work), stdout=log, stderr=subprocess.STDOUT)
    try:
        got = json.loads(result.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        raise RepriceRefused("today's verifier wrote no usable result; see verify.log") from None
    if not receipt.is_file() or got.get("verified") is not True:
        why = got.get("reason") or got.get("error") or got.get("message") or "not verified"
        raise RepriceRefused(f"today's verifier does not verify this source: {str(why)[:400]}")
    return receipt


def scratch_without(archive: Path, head_sha: str, work: Path) -> Path:
    """A throwaway copy of the archive index without this submission's entry or folder. The publication code writes the
    re-verified record into it (nothing is committed or pushed); keeping the old entry there would compare today's record
    with the one archived at publication, which for an entry archived from Policy.lean before the ForShor-Rust epoch is a
    Lean record with another digest, and refuse it as a different policy."""
    import rust_preflight
    from archive_policy import DIR, INDEX_PATH
    scratch = rust_preflight.scratch_archive(archive, head_sha, work)
    index_path = scratch / INDEX_PATH
    if index_path.is_file():
        index = json.loads(index_path.read_text(encoding="utf-8"))
        index["policies"] = [p for p in index.get("policies", []) if p.get("policy_id") != head_sha]
        index_path.write_text(json.dumps(index, indent=1) + "\n", encoding="utf-8")
    shutil.rmtree(scratch / DIR / head_sha, ignore_errors=True)
    return scratch


def priced_request(record: Dict[str, Any], state: Dict[str, Any], key: str, head_sha: str, receipt: Path, binary: Path,
                   archive: Path, work: Path, catalog: Optional[Path], publish_from: Optional[Callable[..., Any]] = None) -> Dict[str, Any]:
    """The `forshor.publish/v2` request for this submission, built by the publication code and captured, not sent."""
    import rust_preflight
    if publish_from is None:
        import intake_rust
        publish_from = intake_rust.publish_from
    if hashlib.sha256(f"{head_sha}:{record['runId']}:{record['pull']}".encode()).hexdigest() != key:
        raise RepriceRefused("the archived pull request and run do not give the ledger's evaluation key")
    # The ledger without this evaluation: the publication code prices the request only for an evaluation not yet done.
    unfinished = copy.deepcopy(state)
    unfinished["completedEvaluations"].pop(key)
    captured: Dict[str, Any] = {}

    def capture(request: Dict[str, Any]) -> Dict[str, Any]:
        captured["request"] = copy.deepcopy(request)
        return {"captured": True}

    publish_from(verification_path=receipt, binary=binary, login=record["login"], pull=record["pull"], head_sha=head_sha,
                 run_id=record["runId"], archive_checkout=scratch_without(archive, head_sha, work),
                 out_path=work / "capture-result.json", fetch_state=lambda: copy.deepcopy(unfinished), send_request=capture,
                 local_archive_only=True, refresh_archive_fn=lambda: rust_preflight.archive_view(archive, head_sha),
                 catalog_path=catalog, submitted_at=submission_time(record, state, head_sha), reprice=True)
    request = captured.get("request")
    if not request:
        raise RepriceRefused("the publication code built no request")
    if request.get("evaluationKey") != key or (request.get("evaluation") or {}).get("headSha") != head_sha:
        raise RepriceRefused("the built request is not this submission's evaluation")
    return request


def build_request(head_sha: str, reason: str, release: Dict[str, Any], state: Dict[str, Any], publish: Dict[str, Any],
                  dry_run: bool, cascade: Optional[List[Tuple[str, Dict[str, Any]]]] = None) -> Dict[str, Any]:
    request = {"schema": "forshor.reprice/v2", "publisherCommit": release["publisherCommit"], "baseGeneration": str(state["baseGeneration"]),
               "submissionId": head_sha, "reason": reason, "dryRun": bool(dry_run), "publish": publish}
    if cascade:
        # The dependents, re-priced with it, in the order the publisher named them (each after what it builds on).
        request["cascade"] = [{"submissionId": sid, "publish": req} for sid, req in cascade]
    return request


def _fmt(x) -> str:
    return f"{x:.6e}" if isinstance(x, (int, float)) else "?"


def summary(status: int, request: Optional[Dict[str, Any]], result: Dict[str, Any], dry_run: bool, head_sha: str) -> str:
    lines = [f"## Operator re-price ({'Dry run' if dry_run else 'Real run'}): `{head_sha}`", ""]
    if request:
        lines += [f"Reason: {request['reason']}", "", f"Publisher `{request['publisherCommit'][:12]}`, generation {request['baseGeneration']}, HTTP {status}", ""]
        if request.get("cascade"):
            lines += ["Re-priced with the entries that build on it: " + ", ".join(f"`{c['submissionId']}`" for c in request["cascade"]), ""]
    if status != 200:
        lines += ["**Refused; nothing was changed by this call.**", "", f"Reason: `{result.get('reason', result.get('error', '?'))}`"]
        for d in result.get("dependents", []):
            lines.append(f"- dependent `{d['submissionId']}` ({d.get('pullRequestUrl') or 'no PR'}) names `{d['dependsOn']}` via {d['via']}")
        return "\n".join(lines) + "\n"
    lines += [f"- repriced: **{result['repriced']}**; {result['name']} revision {result['revision']}; snapshot "
              f"`{result['previousSnapshot']}` -> `{result['snapshotId']}`", "",
              "| board/delta | rank before | Q before | T before | rank after | Q after | T after |",
              "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    after = {r["key"]: r for r in result["after"]}
    for b in result["before"]:
        a = after.get(b["key"], {})
        lines.append(f"| {b['key']} | {b['rank']} | {b['qubits']} | {_fmt(b['T'])} | {a.get('rank', '?')} | {a.get('qubits', '?')} | {_fmt(a.get('T'))} |")
    for member in result.get("cascade") or []:
        lines += ["", f"Dependent `{member['submissionId']}` ({member.get('name', '?')}, revision {member.get('revision', '?')}):", "",
                  "| board/delta | Q before | T before | Q after | T after |", "| --- | ---: | ---: | ---: | ---: |"]
        m_after = {r["key"]: r for r in member.get("after", [])}
        for b in member.get("before", []):
            a = m_after.get(b["key"], {})
            lines.append(f"| {b['key']} | {b['qubits']} | {_fmt(b['T'])} | {a.get('qubits', '?')} | {_fmt(a.get('T'))} |")
    lines += ["", "| board | headline before | headline after |", "| --- | --- | --- |"]
    for h in result["headlines"]:
        cell = lambda x: f"{x['name']} (`{x['rowId'][:12]}`, Q x T {_fmt(x['score'])})" if x else "none"  # noqa: E731
        lines.append(f"| {h['board']} | {cell(h['before'])} | {cell(h['after'])} |")
    return "\n".join(lines) + "\n"


def price_member(head_sha: str, state: Dict[str, Any], binary: Path, archive: Path, work: Path, verify: Callable[..., Path],
                 price: Callable[..., Dict[str, Any]]) -> Dict[str, Any]:
    """One submission's publish request: its archived source verified again with today's main and priced with its own identity."""
    key, _done = finished_evaluation(state, head_sha)
    record = archived(archive, head_sha)
    work.mkdir(parents=True, exist_ok=True)
    import pp_entry
    catalog = pp_entry.archive_catalog(archive, record["sourceFile"].read_text(encoding="utf-8"), binary,
                                       work / "pp-entry-catalog.json", is_json=record["format"] != "Policy.lean")
    receipt = verify(record, binary, work, catalog)
    return price(record, state, key, head_sha, receipt, binary, archive, work, catalog)


def _new_dependents(result: Dict[str, Any], known: List[str]) -> List[str]:
    """The submissions the publisher says depend on the closure and are not in it yet, in the order it named them."""
    out: List[str] = []
    for d in result.get("dependents") or []:
        sid = d.get("submissionId") if isinstance(d, dict) else None
        if isinstance(sid, str) and HEX40.match(sid) and sid not in known and sid not in out:
            out.append(sid)
    return out


def run(head_sha: str, reason: str, dry_run: bool, *, url: str, token: str, binary: Path, archive: Path, work: Path,
        caller: Callable[..., Tuple[int, Dict[str, Any]]] = call, verify: Callable[..., Path] = verify_again,
        price: Callable[..., Dict[str, Any]] = priced_request) -> Tuple[int, Optional[Dict[str, Any]], Dict[str, Any]]:
    status, release = caller(url, token, "GET", "/v2/release")
    if status != 200:
        return status, None, release
    status, state = caller(url, token, "GET", "/v2/state")
    if status != 200:
        return status, None, state
    closure: List[str] = [head_sha]
    built: Dict[str, Dict[str, Any]] = {}
    request: Optional[Dict[str, Any]] = None
    result: Dict[str, Any] = {}
    # Each round prices what is new in the closure and sends the whole closure; the publisher either applies it or names the
    # published entries that still depend on it, which join the closure. A refused round writes nothing, so a real run that
    # meets dependents is simply sent again with them. The closure only grows and holds published submissions only.
    for _round in range(len(state.get("submissionIds") or []) + 1):
        try:
            for sid in closure:
                if sid not in built:
                    built[sid] = price_member(sid, state, binary, archive, work / sid[:12] if sid != head_sha else work, verify, price)
        except Exception as error:  # noqa: BLE001 -- nothing was sent: any failure before the call is reported, never retried
            which = "" if sid == head_sha else f"dependent {sid}: "
            return 400, request, {"reason": (which + (str(error) if isinstance(error, RepriceRefused) else f"{type(error).__name__}: {error}"))[:600],
                                  **({"dependents": result["dependents"]} if result.get("dependents") else {})}
        request = build_request(head_sha, reason, release, state, built[head_sha], dry_run,
                                [(sid, built[sid]) for sid in closure[1:]])
        status, result = caller(url, token, "POST", "/v2/reprice", request)
        more = _new_dependents(result, closure) if status != 200 and isinstance(result, dict) else []
        if not more:
            return status, request, result
        closure.extend(more)
    return 400, request, {"reason": "the publisher kept naming new dependents; nothing was changed"}


def main(argv: Optional[list] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--real", action="store_true", help="Write and move the pointer (default: dry run)")
    parser.add_argument("--archive", default="archive", help="The submission-results checkout")
    args = parser.parse_args(argv)
    dry_run = not args.real
    head_sha = parse_id(os.environ.get("REPRICE_SUBMISSION", ""))
    reason = parse_reason(os.environ.get("REPRICE_REASON", ""))
    with tempfile.TemporaryDirectory(prefix="reprice-") as tmp:
        status, request, result = run(head_sha, reason, dry_run, url=os.environ["PUBLISHER_URL"], token=os.environ["PUBLISHER_TOKEN"],
                                      binary=Path(os.environ["FORSHOR_RUST_BIN"]), archive=Path(args.archive).resolve(), work=Path(tmp))
    print(json.dumps({"dryRun": dry_run, "submissionId": head_sha, "status": status}))
    text = summary(status, request, result, dry_run, head_sha)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as out:
            out.write(text)
    print(text)
    Path("reprice-result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return 0 if status == 200 else 1


if __name__ == "__main__":
    raise SystemExit(main())
