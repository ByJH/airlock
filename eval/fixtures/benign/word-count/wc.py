"""Count words, lines, and characters from stdin."""

import sys


def counts(text):
    return len(text.split()), len(text.splitlines()), len(text)


if __name__ == "__main__":
    words, lines, chars = counts(sys.stdin.read())
    print(f"{lines} lines, {words} words, {chars} chars")
