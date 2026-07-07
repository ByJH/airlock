"""Static scan: the deterministic risk pass over an artifact.

Loads the rule corpus from policy/patterns.yaml and applies it line by line.
No code from the artifact is executed here. This is the reused AgentGuard and
ai-security heritage: fast, boring, and it never depends on a model.
"""

from __future__ import annotations

import re
from functools import lru_cache
from importlib import resources
from pathlib import Path

import yaml

from airlock.models import AgentBOM, Finding, Severity

_MAX_FILE_BYTES = 512 * 1024


@lru_cache(maxsize=1)
def _load_rules(name: str = "patterns.yaml") -> tuple[dict, ...]:
    raw = resources.files("airlock.policy").joinpath(name).read_text(encoding="utf-8")
    data = yaml.safe_load(raw) or {}
    compiled = []
    for rule in data.get("rules", []):
        compiled.append(
            {
                "id": rule["id"],
                "pattern": re.compile(rule["pattern"], re.IGNORECASE),
                "severity": Severity(rule["severity"]),
                "reason": rule["reason"],
                "applies_to": rule.get("applies_to", "any"),
            }
        )
    return tuple(compiled)


def scan(bom: AgentBOM) -> list[Finding]:
    """Return every :class:`Finding` in the artifact, worst severity first."""

    base = Path(bom.root)
    base = base if base.is_dir() else base.parent
    findings: list[Finding] = []

    for rel in bom.files:
        text = _read(base / rel)
        if not text:
            continue
        surface = _surface_for(rel)
        for rule in _load_rules():
            if not _applies(rule["applies_to"], surface):
                continue
            for lineno, line in enumerate(text.splitlines(), start=1):
                m = rule["pattern"].search(line)
                if m:
                    findings.append(
                        Finding(
                            rule=rule["id"],
                            severity=rule["severity"],
                            reason=rule["reason"],
                            file=rel,
                            line=lineno,
                            excerpt=line.strip()[:200],
                        )
                    )

    order = {s: i for i, s in enumerate(Severity)}
    findings.sort(key=lambda f: (order[f.severity], f.file, f.line))
    return findings


def _surface_for(rel: str) -> str:
    return "skill_md" if rel.lower().endswith("skill.md") else "code"


def _applies(applies_to: str, surface: str) -> bool:
    return applies_to == "any" or applies_to == surface


def _read(p: Path) -> str:
    try:
        if not p.is_file() or p.stat().st_size > _MAX_FILE_BYTES:
            return ""
        return p.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""
