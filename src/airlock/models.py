"""Data types shared across the audit pipeline.

Every stage of an audit produces one of these. They are plain, serializable
records so the CLI, the eval harness, the notebook, and the HTTP endpoint all
speak the same shapes.
"""

from __future__ import annotations

import enum
from dataclasses import asdict, dataclass, field


class Severity(str, enum.Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


# Ordered worst-first so the policy can pick the worst signal without a lookup.
SEVERITY_ORDER = [
    Severity.CRITICAL,
    Severity.HIGH,
    Severity.MEDIUM,
    Severity.LOW,
    Severity.INFO,
]


class Decision(str, enum.Enum):
    BLOCK = "block"
    QUARANTINE = "quarantine"
    ALLOW = "allow"


@dataclass(frozen=True)
class Finding:
    """One risky shape located by the deterministic scanner.

    line is 1-indexed, or 0 when the finding is not tied to a single line.
    """

    rule: str
    severity: Severity
    reason: str
    file: str
    line: int
    excerpt: str


@dataclass
class AgentBOM:
    """The bill of materials for the artifact under audit.

    kind is one of "skill", "mcp", or "repo". declared holds parsed SKILL.md
    frontmatter (name, description, declared tools and permissions).
    entrypoints are the executable files a sandbox trial would detonate.
    """

    root: str
    name: str
    kind: str
    files: list[str] = field(default_factory=list)
    declared: dict = field(default_factory=dict)
    entrypoints: list[str] = field(default_factory=list)


@dataclass
class JudgeVerdict:
    """The adversarial reader's structured opinion.

    status is "flagged", "clean", or "skipped" (no key, or the call failed).
    The three booleans are the rubric axes the model answers.
    """

    status: str
    injection: bool = False
    exfiltration: bool = False
    mismatch: bool = False
    rationale: str = ""
    cited_lines: list[str] = field(default_factory=list)
    model: str = ""


@dataclass
class SandboxObservation:
    """What the artifact did when detonated in the hardened container.

    status is "attempted_egress", "touched_canary", "clean", "error", or
    "skipped" (no docker, or nothing executable to run).
    """

    status: str
    detail: str = ""
    attempted_network: bool = False
    touched_canary: bool = False


@dataclass
class Scorecard:
    """The fused result the user sees: a grade, a tier, and a verdict."""

    bom: AgentBOM
    findings: list[Finding]
    verdict: JudgeVerdict
    observation: SandboxObservation
    grade: str
    tier: str
    decision: Decision

    def to_dict(self) -> dict:
        data = asdict(self)
        # Enums serialize to their values for clean JSON.
        data["decision"] = self.decision.value
        data["findings"] = [
            {**asdict(f), "severity": f.severity.value} for f in self.findings
        ]
        return data
