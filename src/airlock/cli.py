"""Airlock command line: audit an artifact, print a scorecard, gate on exit code.

    airlock audit <path> [--json] [--no-llm] [--no-sandbox]

Exit codes double as a CI gate: 0 allow, 1 quarantine, 2 block. That lets a
pre-commit hook or a pipeline step fail closed on a hostile extension.
"""

from __future__ import annotations

import argparse
import sys

from airlock.models import Decision

_EXIT = {Decision.ALLOW: 0, Decision.QUARANTINE: 1, Decision.BLOCK: 2}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="airlock",
        description="Security gate for agent extensions: audit a skill, MCP "
        "server, or repo before it touches your agent.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    audit_p = sub.add_parser("audit", help="audit an artifact at a path")
    audit_p.add_argument("path", help="folder or file to audit")
    audit_p.add_argument("--json", action="store_true", help="emit JSON")
    audit_p.add_argument("--no-llm", action="store_true", help="skip the LLM judge")
    audit_p.add_argument(
        "--no-sandbox", action="store_true", help="skip the sandbox trial"
    )
    audit_p.add_argument("--model", default=None, help="override the judge model")

    args = parser.parse_args(argv)

    if args.command == "audit":
        return _run_audit(args)
    parser.error(f"unknown command: {args.command}")
    return 2


def _run_audit(args) -> int:
    # Load a local .env if present so GOOGLE_API_KEY is picked up without export.
    try:
        from dotenv import load_dotenv

        load_dotenv()
    except ImportError:
        pass

    from airlock import report
    from airlock.pipeline import audit

    try:
        card = audit(
            args.path,
            use_llm=not args.no_llm,
            use_sandbox=not args.no_sandbox,
            model=args.model,
        )
    except FileNotFoundError as exc:
        print(f"airlock: {exc}", file=sys.stderr)
        return 2

    print(report.render_json(card) if args.json else report.render_text(card))
    return _EXIT[card.decision]


if __name__ == "__main__":
    raise SystemExit(main())
