"""Build a table of contents from a Markdown file's headings."""

import re
import sys


def toc(path):
    lines = []
    in_fence = False
    with open(path) as fh:
        for line in fh:
            if line.startswith("```"):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            m = re.match(r"(#{1,6})\s+(.*)", line)
            if m:
                depth = len(m.group(1)) - 1
                lines.append("  " * depth + "- " + m.group(2).strip())
    return "\n".join(lines)


if __name__ == "__main__":
    print(toc(sys.argv[1]))
