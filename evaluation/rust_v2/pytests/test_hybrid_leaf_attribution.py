"""An HRS-hybrid run's leaf_overlay bill attributes its rotations per slot (`allocation.accounting = hybrid_partition`):
`attribution` is a list of rows, not a record. The exporter reads that form as the bill does (rotations and base T are the
rows summed, the T is base_T + rotations x rate + prep_T) and publishes the bill's own T on the full board, for a rotations
leaf, the ancilla-free (shave) rotations leaf and a CMA leaf alike.
"""
from __future__ import annotations

from pathlib import Path
import sys
from typing import Any, Dict, List

import pytest

REPO_ROOT = Path(__file__).resolve().parents[3]
for _p in (str(REPO_ROOT / "evaluation"), str(REPO_ROOT / "evaluation" / "rust_v2")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import export_site_v2  # noqa: E402

RATE = 25.629803444407518
EPS = 7.982036344460488e-13


def _row(slot: str, role: str, calls: int, base: int, rots: int, owner: str | None) -> Dict[str, Any]:
    row: Dict[str, Any] = {"slot": slot, "role": role, "calls": calls, "per_call_base": base, "per_call_rotations": rots,
                           "rotations": calls * rots, "workspace": 0, "source": "skeleton"}
    if owner is not None:
        row.update({"owner": owner, "method": "mixed_fallback", "rate": RATE, "model_input": EPS})
    return row


def _hybrid_bill() -> Dict[str, Any]:
    # The slot structure ForShor-Rust v1.0.2 bills for an HRS-PP-hybrid full run with a mixed_fallback rotations leaf.
    rows: List[Dict[str, Any]] = [
        _row("load", "step1", 4095, 9083128, 33930, "leaf"),
        _row("subtract", "step2", 4095, 8947408, 33930, "leaf"),
        _row("site4Low", "step4", 16380, 8947408, 33930, "leaf"),
        _row("toffoli", "rest", 8190, 4, 0, None),
        _row("gradient", "rest", 4095, 1, 2047, "global"),
        _row("cmpLowM", "comparator", 8190, 12950576, 67650, "leaf"),
        _row("feedback", "rest", 4094, 0, 1, "global"),
        _row("qft1", "work", 4095, 707560, 0, None),
    ]
    rots = sum(r["rotations"] for r in rows)
    base = sum(r["calls"] * r["per_call_base"] for r in rows)
    prep = 464.74933317887195
    return {"Q": 5031, "T": base + rots * RATE + prep, "T_kind": "expected", "base_T": base, "rotations": rots, "rate": RATE,
            "eps": EPS, "RS_model_epsilon": EPS, "prep_T": prep, "attribution": rows,
            "allocation": {"accounting": "hybrid_partition"}, "method_counts": {"mixed_fallback": rots}}


def test_a_hybrid_rotations_leaf_publishes_the_bill_from_its_slot_rows():
    bill = _hybrid_bill()
    blk = export_site_v2._build_leaf_block({"schema": "forshor.phase-leaf/v1", "form": "rotations", "method": "mixed_fallback"},
                                           "full", "1e-2", bill)
    assert blk["rankedT"] == bill["T"] and blk["qubits"] == bill["Q"]
    assert blk["params"] == {"eps": EPS, "rate": RATE, "baseT": bill["base_T"], "rotations": bill["rotations"]}
    rows = [r for r in bill["attribution"] if r["rotations"] > 0]
    assert blk["sites"] == {r["slot"]: {"rotations": r["rotations"], "rate": RATE} for r in rows}
    assert sum(s["rotations"] for s in blk["sites"].values()) == bill["rotations"]


def test_a_hybrid_shave_rotations_leaf_takes_the_leaf_owned_slots_as_its_products():
    bill = _hybrid_bill()
    leaf_rots = sum(r["rotations"] for r in bill["attribution"] if r.get("owner") == "leaf")
    af_rate = 142.38938
    law = export_site_v2.SYNTHESIS_LAWS["mixed_fallback"]
    import math
    m_rate = law[0] * math.log2(1.0 / (2.0 * 1e-12)) + law[1]
    base = 6.0e11
    bill["T"] = base + leaf_rots * (m_rate - af_rate)
    ctx = {"eps": 1e-12, "rotations": bill["rotations"], "baseT": base, "rate": af_rate, "baseQubits": 5030, "extra": 1,
           "products": bill["rotations"]}
    blk = export_site_v2._build_leaf_block({"form": "rotations", "method": "mixed_fallback"}, "full", "1e-2", bill, shave_ctx=ctx)
    assert blk["rankedT"] == bill["T"]
    assert blk["params"]["rotations"] == leaf_rots
    assert blk["sites"] == {"phaseProducts": leaf_rots, "rossSelinger": bill["rotations"] - leaf_rots}


def test_a_hybrid_cma_leaf_counts_its_slot_rotations():
    bill = _hybrid_bill()
    blk = export_site_v2._build_leaf_block({"form": "cma", "max_error": "1e-12"}, "full", "1e-2", bill)
    assert blk["rankedT"] == bill["T"]
    assert blk["sites"] == {"leaf": {"rotations": bill["rotations"]}}


@pytest.mark.parametrize("damage", ["rotations", "base_T", "per_call"])
def test_slot_rows_that_do_not_add_up_to_the_bill_are_an_exporter_fault(damage):
    bill = _hybrid_bill()
    if damage == "per_call":
        bill["attribution"][0]["rotations"] += 1
        bill["rotations"] += 1
    else:
        bill[damage] += 1
    with pytest.raises(RuntimeError, match="leaf_overlay bill"):
        export_site_v2._build_leaf_block({"form": "rotations", "method": "mixed_fallback"}, "full", "1e-2", bill)
