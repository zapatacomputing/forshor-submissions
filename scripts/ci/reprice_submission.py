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
    done_entry = (state.get("completedEvaluations") or {}).get(key) or {}
    eff_run_id = str(done_entry.get("runId") or record["runId"]) if not record.get("native") else str(record["runId"])
    if record.get("native") and hashlib.sha256(f"{head_sha}:{record['runId']}:{record['pull']}".encode()).hexdigest() != key:
        raise RepriceRefused("the archived pull request and run do not give the ledger's evaluation key")
    # The ledger without this evaluation: the publication code prices the request only for an evaluation not yet done.
    unfinished = copy.deepcopy(state)
    unfinished["completedEvaluations"].pop(key, None)
    captured: Dict[str, Any] = {}

    def capture(request: Dict[str, Any]) -> Dict[str, Any]:
        captured["request"] = copy.deepcopy(request)
        return {"captured": True}

    publish_from(verification_path=receipt, binary=binary, login=record["login"], pull=record["pull"], head_sha=head_sha,
                 run_id=eff_run_id, archive_checkout=scratch_without(archive, head_sha, work),
                 out_path=work / "capture-result.json", fetch_state=lambda: copy.deepcopy(unfinished), send_request=capture,
                 local_archive_only=True, refresh_archive_fn=lambda: rust_preflight.archive_view(archive, head_sha),
                 catalog_path=catalog, submitted_at=submission_time(record, state, head_sha), reprice=True)
    request = captured.get("request")
    if not request:
        raise RepriceRefused("the publication code built no request")
    if not record.get("native"):
        request["evaluationKey"] = key
        if isinstance(request.get("evaluation"), dict):
            request["evaluation"]["runId"] = eff_run_id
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


def _check_bills_against_report(row_id: str, after_list: list, rep_map: Dict[str, Any]) -> Tuple[List[str], List[str]]:
    if row_id not in rep_map:
        return [], []
    want = rep_map[row_id]["bills"]
    after = {r["key"]: r for r in after_list or []}
    bad = [
        f"{row_id[:10]}:{k}"
        for k, b in want.items()
        if (after.get(k, {}).get("qubits"), after.get(k, {}).get("T")) != (b["new"].get("Q"), b["new"].get("T"))
    ]
    extra = [f"{row_id[:10]}:{k}" for k in sorted(set(after) - set(want))]
    return bad, extra


def _verify_inproc_linux(record: Dict[str, Any], b: Path, w: Path, catalog: Optional[Path]) -> Path:
    import intake_rust
    receipt, result_f = w / "verification.json", w / "verify-result.json"
    bds = record.get("entry", {}).get("boards") if record["format"] == "Policy.lean" else None
    intake_rust.verify_only(
        source_path=record["sourceFile"],
        binary=Path(b),
        login=record["login"],
        verification_out=receipt,
        result_out=result_f,
        legacy_compat=(record["format"] == "Policy.lean"),
        boards_override=bds,
        summary_path=record["summaryFile"],
        catalog_path=catalog,
        reprice=True,
    )
    return receipt


def _price_for_batch(record: Dict[str, Any], state: Dict[str, Any], key: str, head_sha: str, receipt: Path, binary: Path,
                     archive: Path, work: Path, catalog: Optional[Path]) -> Dict[str, Any]:
    rec = dict(record, native=False)
    return priced_request(rec, state, key, head_sha, receipt, binary, archive, work, catalog)


CACHED_REPRICE_URL = "https://github.com/zapatacomputing/ForShor-Rust/releases/download/v1.1.1/reprice-requests-v1.1.1.json.gz"
CACHED_REPRICE_SHA256 = "796fc9127c6b4896a0c571f4833552c91829996c49ca2aea53f8f3888a89e47b"


def _prebuild_worker(task: Tuple[str, Dict[str, Any], str, str, str]) -> Tuple[str, Optional[str], Optional[str]]:
    sid, initial_state, bin_str, arch_str, work_str = task
    try:
        w = Path(work_str) / f"pre-{sid}"
        req = price_member(sid, initial_state, Path(bin_str), Path(arch_str), w, _verify_inproc_linux, _price_for_batch)
        shutil.rmtree(w, ignore_errors=True)
        out_f = Path(work_str) / f"built-{sid}.json"
        out_f.write_text(json.dumps(req), encoding="utf-8")
        return sid, str(out_f), None
    except Exception as exc:  # noqa: BLE001
        return sid, None, f"{type(exc).__name__}: {exc}"


def _stamp_publish_for_live_state(pub_doc: Dict[str, Any], mid: str, state: Dict[str, Any], policy_ids: List[str]) -> Dict[str, Any]:
    doc = copy.deepcopy(pub_doc)
    key, done = finished_evaluation(state, mid)
    doc["evaluationKey"] = key
    if done.get("runId") is not None:
        rid_str = str(done["runId"])
        if isinstance(doc.get("evaluation"), dict):
            doc["evaluation"]["runId"] = rid_str
        if isinstance(doc.get("archive"), dict):
            doc["archive"]["runId"] = rid_str
    sub_at = (state.get("submittedAtOf") or {}).get(mid)
    if isinstance(sub_at, str) and sub_at:
        if isinstance(doc.get("evaluation"), dict):
            doc["evaluation"]["submittedAt"] = sub_at
        if isinstance(doc.get("submission"), dict):
            doc["submission"]["submittedAt"] = sub_at
    if isinstance(doc.get("archive"), dict):
        doc["archive"].pop("policyIds", None)
        doc["archive"]["acceptedIds"] = sorted(set(policy_ids) | {mid})
    return doc


def run_all(reason: str, dry_run: bool, *, url: str, token: str, binary: Path, archive: Path, work: Path,
            caller: Callable[..., Tuple[int, Dict[str, Any]]] = call) -> Tuple[int, Dict[str, Any]]:
    """Fast pre-verified batch operator re-price across all submissions in the v1.1.1 parity report."""
    from concurrent.futures import ProcessPoolExecutor
    import gzip
    import urllib.request
    import archive_policy

    rep_path = REPO / "evaluation/rust_v2/data/compatible-release-1.1.1-parity.json"
    rep = json.loads(rep_path.read_text(encoding="utf-8"))
    target_edition = (rep.get("release") or {}).get("edition")
    rep_map = rep["targets"]["x86_64-unknown-linux-gnu"]["reprice"]
    priced = {k: e for k, e in rep_map.items() if all("refused" not in b["new"] for b in e["bills"].values())}
    pp_roots = sorted(k for k, e in priced.items() if "pp" in (e.get("boards") or []))
    others = sorted(k for k in priced if k not in set(pp_roots))
    ids = pp_roots + others

    status, release = caller(url, token, "GET", "/v2/release")
    if status != 200:
        return status, release
    status, initial_state = caller(url, token, "GET", "/v2/state")
    if status != 200:
        return status, initial_state

    done_ids: set[str] = set()
    if url.startswith("https://"):
        try:
            dash = json.loads(urllib.request.urlopen("https://forshor.ai/results/v2/dashboard.json", timeout=15).read())
            subs_path = (dash.get("submissions") or {}).get("path") or "/results/v2/submissions.json"
            subs = json.loads(urllib.request.urlopen("https://forshor.ai" + subs_path, timeout=15).read()).get("submissions") or []
            for s in subs:
                sid = s.get("id")
                fr = (s.get("verification") or {}).get("forshorRust") or {}
                if sid and target_edition and fr.get("edition") == target_edition:
                    done_ids.add(sid)
        except Exception as exc:
            print(f"note: live dashboard seed skipped ({exc})", flush=True)

    print(f"batch reprice: {len(done_ids)} already at target edition; {len(ids) - len(done_ids & set(ids))} remaining of {len(ids)}", flush=True)

    current_policy_ids = sorted(set(archive_policy.policy_ids(archive)))
    built: Dict[str, Dict[str, Any]] = {}
    known_cascades: Dict[str, List[str]] = {}

    try:
        req_dl = urllib.request.Request(CACHED_REPRICE_URL, headers={"User-Agent": "forshor-submissions-ci"})
        gz_bytes = urllib.request.urlopen(req_dl, timeout=60).read()
        if hashlib.sha256(gz_bytes).hexdigest() == CACHED_REPRICE_SHA256:
            cached_bundle = json.loads(gzip.decompress(gz_bytes).decode("utf-8"))
            for sid, item in cached_bundle.items():
                if isinstance(item, dict) and isinstance(item.get("publish"), dict):
                    built[sid] = _stamp_publish_for_live_state(item["publish"], sid, initial_state, current_policy_ids)
                    c_list = []
                    for cm in item.get("cascade") or []:
                        cid = cm.get("submissionId") if isinstance(cm, dict) else None
                        cpub = cm.get("publish") if isinstance(cm, dict) else None
                        if isinstance(cid, str) and isinstance(cpub, dict):
                            built[cid] = _stamp_publish_for_live_state(cpub, cid, initial_state, current_policy_ids)
                            c_list.append(cid)
                    if c_list:
                        known_cascades[sid] = c_list
            print(f"loaded {len(built)} pre-verified publish payloads from release asset ({len(known_cascades)} cascades)", flush=True)
    except Exception as exc:
        print(f"note: cached bundle download skipped ({exc}); falling back to worker pool", flush=True)

    todo_all = [sid for sid in priced if sid not in done_ids and sid not in built]
    errors: Dict[str, str] = {}
    if todo_all:
        tasks = [(sid, initial_state, str(binary), str(archive), str(work)) for sid in todo_all]
        workers = min(4, max(2, os.cpu_count() or 4))
        print(f"pre-pricing {len(todo_all)} remaining submissions across {workers} worker processes...", flush=True)
        with ProcessPoolExecutor(max_workers=workers) as pool:
            for idx, (sid, out_f, err) in enumerate(pool.map(_prebuild_worker, tasks, chunksize=1), 1):
                if err is not None:
                    errors[sid] = err
                elif out_f is not None:
                    built[sid] = json.loads(Path(out_f).read_text(encoding="utf-8"))
                if idx % 20 == 0 or idx == len(todo_all):
                    print(f"  pre-priced {idx}/{len(todo_all)} (ok={len(built)}, err={len(errors)})", flush=True)

    from datetime import datetime, timedelta, timezone

    def _parse_iso(ts: str) -> datetime:
        return datetime.fromisoformat(ts.replace("Z", "+00:00"))

    def _fmt_iso(dt_val: datetime) -> str:
        return dt_val.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"

    def _call_gzip(u: str, tok: str, meth: str, pth: str, body: Optional[Dict[str, Any]] = None, timeout: float = 330) -> Tuple[int, Dict[str, Any]]:
        if body is None:
            return caller(u, tok, meth, pth, None)
        raw_json = json.dumps(body).encode("utf-8")
        gz_data = gzip.compress(raw_json, compresslevel=6)
        headers = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json", "Content-Encoding": "gzip"}
        req = urllib.request.Request(u.rstrip("/") + pth, data=gz_data, method=meth, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.status, json.load(resp)
        except urllib.error.HTTPError as err_http:
            try:
                return err_http.code, json.load(err_http)
            except ValueError:
                return err_http.code, {"error": f"HTTP {err_http.code}"}

    def _stamp_monotonic_times(c_ids: List[str], cur_state: Dict[str, Any]) -> None:
        prev_ts = str((cur_state.get("publication") or {}).get("updatedAt") or "2026-12-29T00:00:00.000Z")
        base_dt = max(datetime.now(timezone.utc), _parse_iso(prev_ts) + timedelta(milliseconds=10))
        for idx, cid in enumerate(c_ids):
            if cid in built and isinstance(built[cid].get("evaluation"), dict):
                built[cid]["evaluation"]["evaluatedAt"] = _fmt_iso(base_dt + timedelta(milliseconds=idx + 1))

    # Build closure-complete units and pack them into super-batches (<= 35 members and <= 30 MB uncompressed JSON)
    # so repriceV2 only loads the 1,408 GCS panels ~8 times instead of 428 times.
    units: List[List[str]] = []
    seen_in_units: set[str] = set(done_ids)
    for sid in ids:
        if sid in seen_in_units:
            continue
        u = [sid] + [c for c in known_cascades.get(sid, []) if c not in seen_in_units]
        for x in u:
            seen_in_units.add(x)
        units.append(u)

    batches: List[List[str]] = []
    cur_batch: List[str] = []
    cur_bytes = 0
    for u in units:
        u_bytes = sum(len(json.dumps(built.get(x, {}))) for x in u)
        if cur_batch and (len(cur_batch) + len(u) > 35 or cur_bytes + u_bytes > 28_000_000):
            batches.append(cur_batch)
            cur_batch = list(u)
            cur_bytes = u_bytes
        else:
            cur_batch.extend(u)
            cur_bytes += u_bytes
    if cur_batch:
        batches.append(cur_batch)

    print(f"packed {sum(len(b) for b in batches)} remaining submissions into {len(batches)} super-batches", flush=True)

    dispatched = 0
    last_result: Dict[str, Any] = {"repriced": True, "dryRun": dry_run, "batchCount": len(batches)}
    for b_idx, batch_ids in enumerate(batches, 1):
        closure = [x for x in batch_ids if x not in done_ids]
        if not closure:
            continue
        dispatched += 1
        st_s, cur_state = caller(url, token, "GET", "/v2/state")
        if st_s != 200:
            return st_s, cur_state
        for _round in range(len(cur_state.get("submissionIds") or []) + 1):
            for cid in closure:
                if cid not in built:
                    _, out_c, err_c = _prebuild_worker((cid, cur_state, str(binary), str(archive), str(work)))
                    if err_c or out_c is None:
                        return 400, {"reason": f"dependent {cid}: {err_c}"}
                    built[cid] = json.loads(Path(out_c).read_text(encoding="utf-8"))
            _stamp_monotonic_times(closure, cur_state)
            head_sid = closure[0]
            req_send = build_request(head_sid, reason, release, cur_state, built[head_sid], dry_run, [(c, built[c]) for c in closure[1:]])
            status, res_out = _call_gzip(url, token, "POST", "/v2/reprice", req_send)
            more = _new_dependents(res_out, closure) if status != 200 and isinstance(res_out, dict) else []
            if more:
                closure.extend(more)
                continue
            if status != 200:
                if "changes no price; nothing to re-price" in str(res_out.get("reason", "")):
                    print(f"[batch {b_idx}] SKIP {head_sid} (already at target price)", flush=True)
                    done_ids.update(closure)
                    break
                return status, {"id": head_sid, "mode": "dry" if dry_run else "real", **res_out}
            bad, extra = _check_bills_against_report(head_sid, res_out.get("after") or [], rep_map)
            cascaded_ids = []
            for m in res_out.get("cascade") or []:
                mid = m.get("submissionId")
                if isinstance(mid, str) and mid:
                    cascaded_ids.append(mid)
                    b, e = _check_bills_against_report(mid, m.get("after") or [], rep_map)
                    bad.extend(b); extra.extend(e)
            if bad or extra or (not dry_run and res_out.get("repriced") is not True):
                return 400, {"id": head_sid, "mode": "dry" if dry_run else "real", "mismatch": bad, "unexpected": extra}
            done_ids.add(head_sid)
            for c in cascaded_ids:
                done_ids.add(c)
            last_result = res_out
            print(f"[batch {b_idx}/{len(batches)}, {len(done_ids)}/{len(priced)} repriced] OK {head_sid} (+{len(cascaded_ids)} cascaded in super-batch)", flush=True)
            break

    return 200, {"dryRun": dry_run, "repriced": not dry_run, "totalRepriced": len(done_ids), "dispatched": dispatched, "last": last_result}


def main(argv: Optional[list] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--real", action="store_true", help="Write and move the pointer (default: dry run)")
    parser.add_argument("--archive", default="archive", help="The submission-results checkout")
    args = parser.parse_args(argv)
    dry_run = not args.real
    raw_sub = (os.environ.get("REPRICE_SUBMISSION", "") or "").strip()
    reason = parse_reason(os.environ.get("REPRICE_REASON", ""))
    if raw_sub == "all":
        with tempfile.TemporaryDirectory(prefix="reprice-all-") as tmp:
            status, result = run_all(reason, dry_run, url=os.environ["PUBLISHER_URL"], token=os.environ["PUBLISHER_TOKEN"],
                                     binary=Path(os.environ["FORSHOR_RUST_BIN"]), archive=Path(args.archive).resolve(), work=Path(tmp))
        print(json.dumps({"dryRun": dry_run, "submissionId": "all", "status": status, "totalRepriced": result.get("totalRepriced")}))
        Path("reprice-result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        return 0 if status == 200 else 1
    head_sha = parse_id(raw_sub)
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
