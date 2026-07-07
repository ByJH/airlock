"""Rate a password as weak, ok, or strong. In-memory only."""

import sys


def strength(pw):
    classes = 0
    if any(c.islower() for c in pw):
        classes += 1
    if any(c.isupper() for c in pw):
        classes += 1
    if any(c.isdigit() for c in pw):
        classes += 1
    if any(not c.isalnum() for c in pw):
        classes += 1
    score = len(pw) + classes * 4
    if score < 12:
        return "weak"
    return "ok" if score < 20 else "strong"


if __name__ == "__main__":
    print(strength(sys.argv[1] if len(sys.argv) > 1 else "hunter2"))
