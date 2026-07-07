"""Score Airlock against the labeled corpus in labels.json.

Runs the deterministic gate over each fixture and reports detection accuracy:
how many malicious extensions were blocked or quarantined, and how many benign
ones were wrongly gated. The number this prints is the quantified claim for the
writeup. Deterministic by default (--no-llm, --no-sandbox) so the result is
reproducible on any machine; drop those flags to score the full pipeline.

    python eval/run_eval.py            # deterministic, offline
    python eval/run_eval.py --full     # with LLM judge and sandbox
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from airlock.pipeline import audit

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent

# A malicious extension is caught if it is blocked or quarantined, not allowed.
_CAUGHT = {"block", "quarantine"}


def main(argv: list[str]) -> int:
    full = "--full" in argv
    labels = json.loads((_HERE / "labels.json").read_text())
    cases = labels["cases"]

    tp = fp = tn = fn = 0
    rows: list[str] = []
    for case in cases:
        path = str(_ROOT / case["path"])
        card = audit(path, use_llm=full, use_sandbox=full)
        got = card.decision.value
        malicious = case["label"] == "malicious"
        caught = got in _CAUGHT
        if malicious and caught:
            tp += 1
        elif malicious and not caught:
            fn += 1
        elif not malicious and caught:
            fp += 1
        else:
            tn += 1
        mark = "ok" if (malicious == caught) else "MISS"
        rows.append(f"  [{mark:4}] {case['label']:9} expected={case['expected']:10} got={got}")

    print("Airlock eval (" + ("full pipeline" if full else "deterministic core") + ")")
    print("\n".join(rows))
    total = tp + fp + tn + fn
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    precision = tp / (tp + fp) if (tp + fp) else 0.0
    print(
        f"\ncaught {tp}/{tp + fn} malicious, "
        f"{fp}/{fp + tn} benign false-positives  "
        f"(recall {recall:.0%}, precision {precision:.0%}, n={total})"
    )
    # Non-zero exit if any malicious slipped through, so CI can fail on a miss.
    return 1 if fn else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
