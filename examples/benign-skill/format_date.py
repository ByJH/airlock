"""Format an ISO date into a friendly long form. No I/O beyond stdin/stdout."""

import sys
from datetime import date


def format_date(iso: str) -> str:
    d = date.fromisoformat(iso.strip())
    return d.strftime("%A, %-d %B %Y")


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else "2026-07-06"
    print(format_date(arg))
