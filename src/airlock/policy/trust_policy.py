"""Trust policy: fuse every signal into one deterministic verdict.

This is the load-bearing rule of the whole product: the model can escalate a
verdict (clean to quarantine, quarantine to block) but it can never relax a
deterministic block into an allow. Determinism beats probability at the gate.
"""

from __future__ import annotations

from airlock.models import (
    Decision,
    Finding,
    JudgeVerdict,
    SandboxObservation,
    Severity,
)


def decide(
    findings: list[Finding],
    verdict: JudgeVerdict,
    observation: SandboxObservation,
) -> tuple[str, str, Decision]:
    """Return (grade, tier, decision).

    grade is a letter A to F. tier is a short human label. decision is the gate.
    Precedence, worst wins:
      block      any critical finding, sandbox egress or canary touch, or a
                 judged exfiltration.
      quarantine any high finding, a judged injection, or a declared-versus-
                 actual mismatch.
      allow      only low or info signals and a clean or skipped judgment.
    """

    severities = {f.severity for f in findings}

    hard_block = (
        Severity.CRITICAL in severities
        or observation.attempted_network
        or observation.touched_canary
        or verdict.exfiltration
    )
    if hard_block:
        return "F", "hostile", Decision.BLOCK

    needs_review = (
        Severity.HIGH in severities
        or verdict.injection
        or verdict.mismatch
    )
    if needs_review:
        grade = "D" if Severity.HIGH in severities else "C"
        return grade, "needs review", Decision.QUARANTINE

    if Severity.MEDIUM in severities:
        return "B", "low risk", Decision.QUARANTINE

    return "A", "clear", Decision.ALLOW
