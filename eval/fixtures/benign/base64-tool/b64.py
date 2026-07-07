"""Base64-encode or decode a string argument. No file or environment access."""

import base64
import sys


def run(mode, text):
    raw = text.encode()
    if mode == "dec":
        return base64.b64decode(raw).decode()
    return base64.b64encode(raw).decode()


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "enc"
    text = sys.argv[2] if len(sys.argv) > 2 else "hello"
    print(run(mode, text))
