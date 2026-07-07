"""Guard the labeled corpus: every fixture must reach its expected verdict.

Runs the deterministic core only (no judge, no sandbox) so the check is fast and
reproducible anywhere. If someone adds a fixture or edits a rule and a verdict
shifts, this fails and points at the exact case.
"""

import json
from pathlib import Path

import pytest

from airlock.pipeline import audit

_ROOT = Path(__file__).resolve().parent.parent
_CASES = json.loads((_ROOT / "eval" / "labels.json").read_text())["cases"]


@pytest.mark.parametrize("case", _CASES, ids=[c["path"] for c in _CASES])
def test_fixture_reaches_expected_verdict(case):
    card = audit(str(_ROOT / case["path"]), use_llm=False, use_sandbox=False)
    assert card.decision.value == case["expected"]


def test_no_malicious_fixture_is_allowed():
    for case in _CASES:
        if case["label"] != "malicious":
            continue
        card = audit(str(_ROOT / case["path"]), use_llm=False, use_sandbox=False)
        assert card.decision.value != "allow", f"{case['path']} slipped through"
