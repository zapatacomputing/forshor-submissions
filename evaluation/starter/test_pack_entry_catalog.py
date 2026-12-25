#!/usr/bin/env python3
"""The starter hands the pinned binary the PhaseProduct entry a design names, as the hosted check does."""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path[:0] = [str(REPO / "scripts" / "ci"), str(REPO)]

spec = importlib.util.spec_from_file_location("starter_pack", HERE / "pack" / "starter.py")
starter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(starter)
import pp_entry  # noqa: E402

ENTRY = "ab" * 20
VERIFICATION = {"route": "rust_v2", "digest": "d" * 64, "boards": ["pp"],
                "canonicalSubmission": {"board": "pp", "request": {"mode": "PhaseProduct", "bands": [], "sliced_add": True},
                                        "submitted": {"submitted_phase_leaf": {"form": "signed_product"}, "submitted_readout": "x"}},
                "bills": {"pp/1e-2": {"Q": 4501, "T": 8872698.5}}}


def test_the_row_is_the_hosted_checks_row():
    assert starter.entry_catalog_row(ENTRY, VERIFICATION) == pp_entry.catalog_row(ENTRY, VERIFICATION)
    assert starter.entry_catalog_row(ENTRY, {**VERIFICATION, "route": "lean"}) is None


def test_an_unknown_entry_is_fetched_once_and_the_binary_asked_again(tmp_path, monkeypatch):
    binary = tmp_path / "forshor"
    binary.write_text(f"""#!{sys.executable}
import json, sys
argv = sys.argv[1:]
sys.stdin.read()
known = "--catalog" in argv and any(r["id"] == "{ENTRY}" for r in json.load(open(argv[argv.index("--catalog") + 1])))
print(json.dumps({{"ok": True, "state": "priced"}} if known else {{"ok": False, "reason": "unknown_head", "stage": "methods"}}))
""")
    binary.chmod(0o755)
    monkeypatch.setattr(starter, "HERE", tmp_path)
    monkeypatch.setattr(starter, "build_cli_payload", lambda payload: payload)
    asked = []

    def fetch(url):
        asked.append(url)
        return json.dumps(VERIFICATION).encode()
    real = starter.fetch_entry_catalog
    monkeypatch.setattr(starter, "fetch_entry_catalog", lambda entry: real(entry, fetch=fetch))
    starter.set_catalog(None)
    reply = starter.invoke_forshor_eval(binary, {"board": "full", "phaseProductEntry": ENTRY})
    assert reply.get("ok") is True
    assert asked and asked[0].endswith(f"/results/policy-submissions/{ENTRY}/verification.json?ref=submission-results")
    starter.invoke_forshor_eval(binary, {"board": "full", "phaseProductEntry": ENTRY})
    assert len(asked) == 1, "the overlay is cached"


def test_an_explicit_catalog_is_passed_through(tmp_path, monkeypatch):
    seen = tmp_path / "argv.json"
    binary = tmp_path / "forshor"
    binary.write_text(f"""#!{sys.executable}
import json, sys
sys.stdin.read()
json.dump(sys.argv[1:], open({str(seen)!r}, "w"))
print(json.dumps({{"ok": True}}))
""")
    binary.chmod(0o755)
    monkeypatch.setattr(starter, "build_cli_payload", lambda payload: payload)
    starter.set_catalog(tmp_path / "mine.json")
    try:
        starter.invoke_forshor_eval(binary, {"board": "pp"})
    finally:
        starter.set_catalog(None)
    assert json.loads(seen.read_text()) == ["--clean", "--catalog", str(tmp_path / "mine.json")]
