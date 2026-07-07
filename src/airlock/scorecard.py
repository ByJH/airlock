"""Assemble the final scorecard from every stage's output."""

from __future__ import annotations

from airlock.models import (
    AgentBOM,
    Finding,
    JudgeVerdict,
    SandboxObservation,
    Scorecard,
)
from airlock.policy.trust_policy import decide


def build_scorecard(
    bom: AgentBOM,
    findings: list[Finding],
    verdict: JudgeVerdict,
    observation: SandboxObservation,
) -> Scorecard:
    grade, tier, decision = decide(findings, verdict, observation)
    return Scorecard(
        bom=bom,
        findings=findings,
        verdict=verdict,
        observation=observation,
        grade=grade,
        tier=tier,
        decision=decision,
    )
