"""A rotations or CMA leaf prices the declared synthesis method itself, so the full run does not also publish that method as a
separate synthesis price (the results contract refuses the pair, and the rotations would be stated twice). A signed-product leaf
and the ForShor-Rust leaf forms leave the run's rotations alone, so the synthesis price stays beside them. The live case (an
archived HRS-hybrid entry with a mixed_fallback design and leaf) runs when FORSHOR_RUST_TEST_BIN names the pinned binary and
FORSHOR_TEST_ARCHIVE a results checkout holding it."""
from __future__ import annotations

import json
import os
from pathlib import Path
import sys

import pytest

REPO_ROOT = Path(__file__).resolve().parents[3]
for _p in (str(REPO_ROOT / "evaluation"), str(REPO_ROOT / "evaluation" / "rust_v2")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import export_site_v2  # noqa: E402


@pytest.mark.parametrize("form,separate", [("rotations", False), ("cma", False), ("signed_product", True), ("hwp", True),
                                           ("load_free_leaf_p", True), (None, True)])
def test_only_a_leaf_that_prices_the_method_replaces_the_synthesis_price(form, separate):
    submitted = {"submitted_full_run": {"design": {"synthesis": "mixed_fallback"}}}
    if form:
        submitted["submitted_phase_leaf"] = {"form": form, "method": "mixed_fallback"}
    assert export_site_v2._separate_synthesis_price(submitted) is separate


ENTRY = "cd970da5fc50"


def test_an_hrs_hybrid_rotations_leaf_publishes_once_at_the_bill():
    binary, archive = os.environ.get("FORSHOR_RUST_TEST_BIN", ""), os.environ.get("FORSHOR_TEST_ARCHIVE", "")
    if not (binary and Path(binary).is_file() and archive and Path(archive).is_dir()):
        pytest.skip("needs FORSHOR_RUST_TEST_BIN and FORSHOR_TEST_ARCHIVE")
    folder = next((p for p in (Path(archive) / "results/policy-submissions").iterdir() if p.name.startswith(ENTRY)), None)
    if folder is None:
        pytest.skip(f"{ENTRY} not in the archive")
    import hashlib
    import intake_rust
    record = json.loads((folder / "verification.json").read_text())
    text = (folder / "Policy.lean").read_text()
    stub = {"sourceFormat": "Policy.lean", "sourceText": text, "sourceSha256": hashlib.sha256(text.encode()).hexdigest(),
            "createdAt": record.get("createdAt")}
    v = intake_rust.reverify_record(stub, binary=Path(binary), login=record.get("login") or "x")
    sealed: dict = {}
    for key in v["bills"]:
        board, delta = key.split("/", 1)
        sealed.setdefault(board, []).append(delta)
    pub, _ = export_site_v2.export_publish_request(v["canonicalSubmission"], Path(binary), mode_profile="rust_v21",
                                                   head_sha="0" * 40, sealed_deltas=sealed)
    intake_rust.require_request_matches_bills(pub, v["bills"])
    full = [p for p in pub["priced"] if p["board"] == "full"]
    assert full
    for p in full:
        fr = p["panel"]["fullRun"]
        assert "leaf" in fr and "synthesis" not in fr and "expected" not in fr
        assert p["row"]["T"] == fr["leaf"]["rankedT"]
        assert p["row"]["T"] == v["bills"][f"full/{p['delta']}"]["T"]
