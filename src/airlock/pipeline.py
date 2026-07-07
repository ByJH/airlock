"""The audit pipeline: recon, scan, judge, sandbox, gate.

This is the plain reference path. It always runs, offline, with the LLM judge
and the sandbox as optional enrichment. The ADK multi-agent path in
airlock.agents.adk_pipeline orchestrates these same stages for the capstone
demonstration; both converge on build_scorecard so the verdict is identical.
"""

from __future__ import annotations

from airlock import judge as judge_stage
from airlock import recon, sandbox, static_scan
from airlock.models import JudgeVerdict, SandboxObservation, Scorecard
from airlock.scorecard import build_scorecard


def audit(
    path: str,
    *,
    use_llm: bool = True,
    use_sandbox: bool = True,
    api_key: str | None = None,
    model: str | None = None,
) -> Scorecard:
    """Audit the artifact at ``path`` and return its :class:`Scorecard`.

    use_llm and use_sandbox gate the two optional stages; when off (or when the
    key or Docker are unavailable) those stages report "skipped" and the
    deterministic scan plus policy still produce a verdict.
    """

    bom = recon.build_bom(path)
    findings = static_scan.scan(bom)

    verdict = (
        judge_stage.judge(bom, model=model, api_key=api_key)
        if use_llm
        else JudgeVerdict(status="skipped", rationale="judge disabled")
    )

    observation = (
        sandbox.trial(bom)
        if use_sandbox
        else SandboxObservation(status="skipped", detail="sandbox disabled")
    )

    return build_scorecard(bom, findings, verdict, observation)
