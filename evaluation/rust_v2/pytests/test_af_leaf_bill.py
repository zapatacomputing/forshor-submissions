"""An ancilla-free (overflow "shave") rotations leaf is ranked at ForShor-Rust's own leaf_overlay bill, over the bill's leaf
sites (on a coherent full run the exponent IQFT stays Ross-Selinger), with the synthesis law only as a cross-check. The
live-binary case runs when FORSHOR_RUST_TEST_BIN names the pinned binary.
"""
from __future__ import annotations

import copy
import json
import os
from pathlib import Path
import sys
from typing import Any, Dict

import pytest

REPO_ROOT = Path(__file__).resolve().parents[3]
for _p in (str(REPO_ROOT / "evaluation"), str(REPO_ROOT / "evaluation" / "rust_v2"), str(REPO_ROOT / "evaluation" / "starter" / "pack"),
           str(Path(__file__).resolve().parent)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import export_site_v2  # noqa: E402
import intake_rust  # noqa: E402
import starter  # noqa: E402
from test_rust_v2 import _mock_forshor_runner, _sample_pp_submission  # noqa: E402

TEMPLATES = REPO_ROOT / "evaluation" / "starter" / "pack" / "templates"
ALL = ("1e-2", "3e-4", "1e-4", "1e-6")
POOL_EXHAUSTED = 'forshor refused request: {"code":"E:error_pool_exhausted","reason":"the leaf rounding error exhausts the pool"}'


def _live_bin() -> Path:
    raw = os.environ.get("FORSHOR_RUST_TEST_BIN", "").strip()
    if not raw or not Path(raw).is_file():
        pytest.skip("FORSHOR_RUST_TEST_BIN not set")
    return Path(raw)



def _af_leaf_bill(*, leaf_rots: int, exponent_rots: int, rate_law: float, rate_rs: float, base: float) -> Dict[str, Any]:
    t = base + leaf_rots * (rate_law - rate_rs)
    return {"Q": 12893, "T": t, "T_kind": "expected", "attribution": {
        "rotations": leaf_rots + exponent_rots, "RS_rate": rate_rs,
        "sites": {"data": {"rotations": leaf_rots // 2, "source": "leaf", "method": "fallback"},
                  "scratch": {"rotations": leaf_rots - leaf_rots // 2, "source": "leaf", "method": "fallback"},
                  "exponent": {"rotations": exponent_rots, "source": "reference", "method": "ross_selinger"}}}}


def test_the_af_rotations_leaf_ranks_at_the_bill_over_its_leaf_sites():
    import math
    eps = 1.3959347003692712e-14
    a, b = export_site_v2.SYNTHESIS_LAWS["fallback"]
    law = a * math.log2(1.0 / (2.0 * eps)) + b
    rs, base = 142.38921775733186, 51187394574042.12
    leaf_rots, exp_rots = 358173888345, 9055218
    bill = _af_leaf_bill(leaf_rots=leaf_rots, exponent_rots=exp_rots, rate_law=law, rate_rs=rs, base=base)
    ctx = {"eps": eps, "rotations": leaf_rots + exp_rots, "baseT": base, "rate": rs, "baseQubits": 12893, "extra": 0,
           "products": leaf_rots + exp_rots}            # the exporter's old count: every rotation of the run
    blk = export_site_v2._build_leaf_block({"form": "rotations", "method": "fallback"}, "full", "1e-2", bill, shave_ctx=ctx)
    assert blk["rankedT"] == bill["T"]
    assert blk["params"]["rotations"] == leaf_rots and blk["sites"] == {"phaseProducts": leaf_rots, "rossSelinger": exp_rots}
    assert blk["params"]["tPerRotation"] == law
    # A bill the law does not reproduce is an exporter fault, never a silently different published price.
    bad = copy.deepcopy(bill)
    bad["T"] *= 1 + 1e-6
    with pytest.raises(RuntimeError, match="ForShor-Rust's bill"):
        export_site_v2._build_leaf_block({"form": "rotations", "method": "fallback"}, "full", "1e-2", bad, shave_ctx=ctx)



def test_live_ancilla_free_rotations_leaf_publishes_the_binary_bill(tmp_path):
    live = _live_bin()
    src = tmp_path / "policy.json"
    af = json.loads((TEMPLATES / "ancilla_free_submission.json").read_text())
    af["submitted"] = {"submitted_phase_leaf": {"schema": "forshor.phase-leaf/v1", "form": "rotations", "method": "fallback"}}
    src.write_text(json.dumps(af), encoding="utf-8")
    intake_rust.verify_only(source_path=src, binary=live, login="alice", verification_out=tmp_path / "v.json",
                            result_out=tmp_path / "r.json")
    v = json.loads((tmp_path / "v.json").read_text())
    pub, _ = export_site_v2.export_publish_request(v["canonicalSubmission"], live, mode_profile="rust_v21")
    intake_rust.require_request_matches_bills(pub, v["bills"])
