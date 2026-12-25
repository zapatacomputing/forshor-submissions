"""A declared `delta` is one of the boards' presets (an exact spelling of one, such as "1/100", is that preset); any other
value is refused as `delta_not_preset` by the intake and the starter pack alike, never accepted and silently ignored.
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



@pytest.mark.parametrize("raw,want", [("1e-2", "1e-2"), ("1/100", "1e-2"), ("10e-3", "1e-2"), ("3/10000", "3e-4"), ("1/1000000", "1e-6")])
def test_an_exact_spelling_of_a_preset_is_that_preset(raw, want):
    doc = _sample_pp_submission()
    doc["delta"] = raw
    assert intake_rust.validate_submission_doc(doc)["delta"] == want
    assert starter.validate_native_submission(doc).get("delta") == want


@pytest.mark.parametrize("raw", ["5e-3", "1/200", "2e-2", "1e-3"])
def test_a_declared_delta_the_boards_do_not_show_is_refused_everywhere(raw):
    doc = _sample_pp_submission()
    doc["delta"] = raw
    with pytest.raises(intake_rust.StrictSubmissionError, match="^delta_not_preset: "):
        intake_rust.validate_submission_doc(doc)
    with pytest.raises(intake_rust.StrictSubmissionError, match="^delta_not_preset: "):
        intake_rust.parse_strict_submission_json(json.dumps(doc).encode())
    with pytest.raises(starter.StarterError, match="^delta_not_preset: "):
        starter.validate_native_submission(doc)
    comp = json.loads((TEMPLATES / "compose_extended_submission.json").read_text())
    comp.update(delta=raw, pool_ppb=4_000_000)            # cases5/d01: the declared pool's budget refusal is never bypassed
    with pytest.raises(intake_rust.StrictSubmissionError, match="^delta_not_preset: "):
        intake_rust.validate_submission_doc(comp)
    with pytest.raises(starter.StarterError, match="^delta_not_preset: "):
        starter.validate_native_submission(comp)


