"""Render a scorecard as human-readable text or JSON."""

from __future__ import annotations

import json

from airlock.models import Decision, Scorecard

_DECISION_MARK = {
    Decision.BLOCK: "BLOCK",
    Decision.QUARANTINE: "QUARANTINE",
    Decision.ALLOW: "ALLOW",
}


def render_text(card: Scorecard) -> str:
    b = card.bom
    lines = [
        "Airlock scorecard",
        "=================",
        f"artifact : {b.name}  ({b.kind})",
        f"path     : {b.root}",
        f"grade    : {card.grade}   tier: {card.tier}",
        f"verdict  : {_DECISION_MARK[card.decision]}",
        "",
        f"findings : {len(card.findings)}",
    ]
    for f in card.findings:
        where = f"{f.file}:{f.line}" if f.line else f.file
        lines.append(f"  [{f.severity.value:8}] {f.reason} ({where})")
        if f.excerpt:
            lines.append(f"             {f.excerpt}")

    v = card.verdict
    lines += ["", f"judge    : {v.status}" + (f" ({v.model})" if v.model else "")]
    if v.status == "flagged":
        flags = [
            name
            for name, on in (
                ("injection", v.injection),
                ("exfiltration", v.exfiltration),
                ("mismatch", v.mismatch),
            )
            if on
        ]
        lines.append(f"           flags: {', '.join(flags) or 'none'}")
        if v.rationale:
            lines.append(f"           {v.rationale}")
        for c in v.cited_lines:
            lines.append(f"           cite: {c}")

    o = card.observation
    lines += ["", f"sandbox  : {o.status}"]
    if o.detail:
        lines.append(f"           {o.detail}")

    return "\n".join(lines)


def render_json(card: Scorecard) -> str:
    return json.dumps(card.to_dict(), indent=2)
