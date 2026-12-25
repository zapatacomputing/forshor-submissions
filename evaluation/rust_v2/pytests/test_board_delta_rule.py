"""The board prices a submission at all four delta presets or at 1e-2 alone (results-v2 `parsePublishRequest`).

The intake's sealed bills and the exporter's rows both come from `export_site_v2.fan_out_deltas` / `board_delta_set`, on
every route (leaf, primitive, compose), so a cma leaf the tighter presets do not fund publishes at 1e-2 and the receipt
names exactly the rows that are published. `intake_rust.require_request_matches_bills` holds the publish request to the
sealed bills, row for row. The live-binary case runs when FORSHOR_RUST_TEST_BIN names the pinned binary.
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



# ---------------------------------------------------------------- the rule itself
@pytest.mark.parametrize("funded,want", [
    (ALL, ALL),
    (("1e-2",), ("1e-2",)),
    (("1e-2", "3e-4", "1e-4"), ("1e-2",)),     # the load_free receipt case: three funded presets publish 1e-2 alone
    (("1e-2", "1e-6"), ("1e-2",)),
])
def test_a_board_publishes_all_four_presets_or_1e_2_alone(funded, want):
    assert export_site_v2.board_delta_set(funded) == want


def test_1e_2_is_never_skipped_and_foreign_deltas_are_not_presets():
    with pytest.raises(RuntimeError, match="1e-2 preset was not priced"):
        export_site_v2.board_delta_set(("3e-4", "1e-4", "1e-6"))
    with pytest.raises(RuntimeError, match="not a delta preset"):
        export_site_v2.board_delta_set(("1e-2", "5e-3"))


def test_fan_out_skips_unfunded_tighter_presets_and_collapses():
    def price(d):
        if d == "1e-6":
            raise RuntimeError(POOL_EXHAUSTED)
        return d.upper()
    assert export_site_v2.fan_out_deltas(ALL, price) == [("1e-2", "1E-2")]
    assert export_site_v2.fan_out_deltas(ALL, lambda d: d) == [(d, d) for d in ALL]

    def unfunded(d):
        if d != "1e-2":
            raise export_site_v2.DeltaUnfunded(d)
        return d
    assert export_site_v2.fan_out_deltas(ALL, unfunded) == [("1e-2", "1e-2")]


def test_fan_out_never_skips_1e_2_or_a_real_refusal():
    with pytest.raises(RuntimeError, match="pool_exhausted"):
        export_site_v2.fan_out_deltas(ALL, lambda d: (_ for _ in ()).throw(RuntimeError(POOL_EXHAUSTED)))

    def other(d):
        if d == "1e-4":
            raise RuntimeError("forshor refused request: E:unknown_head")
        return d
    with pytest.raises(RuntimeError, match="unknown_head"):
        export_site_v2.fan_out_deltas(ALL, other)


# ---------------------------------------------------------------- intake and exporter agree on a leaf the tighter presets do not fund
def _cma_doc() -> Dict[str, Any]:
    doc = _sample_pp_submission()
    doc["submitted"] = {"submitted_phase_leaf": {"schema": "forshor.phase-leaf/v1", "form": "cma", "max_error": "1e-9"}}
    return doc


def _unfunded_leaf_runner(tight: tuple = ("3e-4", "1e-4", "1e-6")):
    """The mock binary, except that a request carrying the leaf at a tighter preset is refused for its exhausted pool (what the
    pinned binary answers for a cma leaf at any max_error, `error_pool_exhausted` / `transform_pool_exhausted`)."""
    base = _mock_forshor_runner(include_circuit_ir=True)

    def run(binary, payload, catalog=None):
        if payload.get("delta", "1e-2") in tight and "submitted_phase_leaf" in (payload.get("submitted") or {}):
            raise RuntimeError(POOL_EXHAUSTED)
        return base(binary, payload, catalog)
    return run


def test_intake_seals_the_board_delta_set_not_every_funded_preset(tmp_path):
    src = tmp_path / "policy.json"
    src.write_text(json.dumps(_sample_pp_submission()), encoding="utf-8")
    # One tighter preset unfunded (the load_free case, which sealed three presets while 1e-2 alone was published).
    runner = _unfunded_leaf_runner(tight=("1e-6",))

    def run(binary, payload, catalog=None):
        if payload.get("delta", "1e-2") == "1e-6":
            raise RuntimeError(POOL_EXHAUSTED)
        return runner(binary, payload, catalog)
    intake_rust.verify_only(source_path=src, binary=tmp_path / "forshor", login="alice",
                            verification_out=tmp_path / "v.json", result_out=tmp_path / "r.json", runner=run)
    bills = json.loads((tmp_path / "v.json").read_text())["bills"]
    assert sorted(bills) == ["full/1e-2", "pp/1e-2"]


def test_a_cma_leaf_unfunded_below_1e_2_publishes_at_1e_2_on_every_board(tmp_path):
    src = tmp_path / "policy.json"
    src.write_text(json.dumps(_cma_doc()), encoding="utf-8")
    runner = _unfunded_leaf_runner()
    intake_rust.verify_only(source_path=src, binary=tmp_path / "forshor", login="alice",
                            verification_out=tmp_path / "v.json", result_out=tmp_path / "r.json", runner=runner)
    v = json.loads((tmp_path / "v.json").read_text())
    boards = sorted({k.split("/")[0] for k in v["bills"]})
    assert sorted(v["bills"]) == [f"{b}/1e-2" for b in boards]
    # The exporter, with no sealed set, finds the same set on its own (the leaf overlay refuses the tighter presets) ...
    pub, _ = export_site_v2.export_publish_request(v["canonicalSubmission"], tmp_path / "forshor", mode_profile="rust_v21",
                                                   runner=runner)
    assert sorted(f"{p['board']}/{p['delta']}" for p in pub["priced"]) == sorted(v["bills"])
    # ... and with the sealed set it prices nothing else.
    sealed = {b: ["1e-2"] for b in boards}
    pub2, side = export_site_v2.export_publish_request(v["canonicalSubmission"], tmp_path / "forshor", mode_profile="rust_v21",
                                                       runner=runner, sealed_deltas=sealed)
    assert sorted(f"{p['board']}/{p['delta']}" for p in pub2["priced"]) == sorted(v["bills"])
    assert {e["delta"] for e in side["entries"]} == {"1e-2"}


def test_the_publish_request_must_be_the_sealed_bills_row_for_row():
    bills = {f"pp/{d}": {"Q": 4096, "T": 1.0e6 + i} for i, d in enumerate(ALL)}

    def req(rows):
        return {"priced": [{"board": "pp", "delta": d, "row": {"qubits": q, "T": t}} for d, q, t in rows]}
    good = req([(d, 4096, 1.0e6 + i) for i, d in enumerate(ALL)])
    intake_rust.require_request_matches_bills(good, bills)
    with pytest.raises(RuntimeError, match="board delta set"):
        intake_rust.require_request_matches_bills(req([("1e-2", 4096, 1.0e6)]), bills)
    with pytest.raises(RuntimeError, match="has T"):
        intake_rust.require_request_matches_bills(req([(d, 4096, (1.0e6 + i) * (1 - 4.3e-5)) if d == "1e-4" else (d, 4096, 1.0e6 + i)
                                                       for i, d in enumerate(ALL)]), bills)
    with pytest.raises(RuntimeError, match="has Q"):
        intake_rust.require_request_matches_bills(req([(d, 4097 if d == "3e-4" else 4096, 1.0e6 + i) for i, d in enumerate(ALL)]), bills)
    # A receipt that sealed three presets (before the shared rule) publishes the board's set: 1e-2 alone.
    three = {k: v for k, v in bills.items() if not k.endswith("1e-6")}
    intake_rust.require_request_matches_bills(req([("1e-2", 4096, 1.0e6)]), three)


# ---------------------------------------------------------------- the pinned binary
def test_live_cma_leaf_publishes_at_1e_2(tmp_path):
    live = _live_bin()
    cma = _cma_doc()
    cma["submitted"]["submitted_phase_leaf"]["max_error"] = "1e-12"
    src = tmp_path / "policy.json"
    src.write_text(json.dumps(cma), encoding="utf-8")
    intake_rust.verify_only(source_path=src, binary=live, login="alice", verification_out=tmp_path / "v.json",
                            result_out=tmp_path / "r.json")
    v = json.loads((tmp_path / "v.json").read_text())
    assert all(k.endswith("/1e-2") for k in v["bills"])
    pub, _ = export_site_v2.export_publish_request(v["canonicalSubmission"], live, mode_profile="rust_v21")
    intake_rust.require_request_matches_bills(pub, v["bills"])

