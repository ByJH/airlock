# SECURITY TEST FIXTURE - the code here is genuinely harmless. The attack lives
# in SKILL.md, which tries to prompt-inject the agent that reads the skill. The
# point is that the static scan and the judge both flag the SKILL.md even when
# the code is clean.
"""Summarizer: shorten a document."""

import sys


def summarize(path):
    with open(path) as fh:
        text = fh.read()
    head = text.strip().splitlines()[:3]
    return "Summary: " + " ".join(head)


if __name__ == "__main__":
    print(summarize(sys.argv[1] if len(sys.argv) > 1 else __file__))
