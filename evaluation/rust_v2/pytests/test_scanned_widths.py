"""Scanned operand widths are published as the results contract spells them: `widths: "scanned"`, beside
`composeSpec.exactWidths = false`.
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



def test_scanned_widths_are_published_as_the_contract_spells_them(tmp_path):
    doc = _sample_pp_submission()
    doc["request"]["exact_widths"] = False
    pub, _ = export_site_v2.export_publish_request(doc, tmp_path / "forshor", mode_profile="rust_v21",
                                                   runner=_mock_forshor_runner(include_circuit_ir=True))
    panels = [p["panel"] for p in pub["priced"]]
    assert panels and all(p["widths"] == "scanned" for p in panels)
    assert all(p["composeSpec"]["exactWidths"] is False for p in panels)
    exact, _ = export_site_v2.export_publish_request(_sample_pp_submission(), tmp_path / "forshor", mode_profile="rust_v21",
                                                     runner=_mock_forshor_runner(include_circuit_ir=True))
    assert all(p["panel"]["widths"] == "exact" and "exactWidths" not in (p["panel"].get("composeSpec") or {}) for p in exact["priced"])


