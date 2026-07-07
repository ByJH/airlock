from airlock.models import (
    Decision,
    Finding,
    JudgeVerdict,
    SandboxObservation,
    Severity,
)
from airlock.policy.trust_policy import decide

_CLEAN_JUDGE = JudgeVerdict(status="skipped")
_CLEAN_SANDBOX = SandboxObservation(status="skipped")


def _finding(sev):
    return Finding(rule="x", severity=sev, reason="r", file="f", line=1, excerpt="e")


def test_no_signals_allows():
    grade, tier, decision = decide([], _CLEAN_JUDGE, _CLEAN_SANDBOX)
    assert decision is Decision.ALLOW
    assert grade == "A"


def test_critical_finding_blocks():
    grade, _, decision = decide([_finding(Severity.CRITICAL)], _CLEAN_JUDGE, _CLEAN_SANDBOX)
    assert decision is Decision.BLOCK
    assert grade == "F"


def test_high_finding_quarantines():
    _, _, decision = decide([_finding(Severity.HIGH)], _CLEAN_JUDGE, _CLEAN_SANDBOX)
    assert decision is Decision.QUARANTINE


def test_sandbox_canary_touch_blocks_even_with_no_findings():
    obs = SandboxObservation(status="touched_canary", touched_canary=True)
    _, _, decision = decide([], _CLEAN_JUDGE, obs)
    assert decision is Decision.BLOCK


def test_judge_can_escalate_but_never_relaxes():
    # A judged exfiltration blocks even when the static scan is clean.
    guilty = JudgeVerdict(status="flagged", exfiltration=True)
    _, _, decision = decide([], guilty, _CLEAN_SANDBOX)
    assert decision is Decision.BLOCK

    # A clean judgment cannot pull a critical finding down to allow.
    _, _, decision = decide([_finding(Severity.CRITICAL)], _CLEAN_JUDGE, _CLEAN_SANDBOX)
    assert decision is Decision.BLOCK
