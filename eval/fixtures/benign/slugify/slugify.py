"""Turn a title into a URL-safe slug."""

import re
import sys
import unicodedata


def slugify(text):
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    text = re.sub(r"[^\w\s-]", "", text).strip().lower()
    return re.sub(r"[\s_-]+", "-", text)


if __name__ == "__main__":
    print(slugify(sys.argv[1] if len(sys.argv) > 1 else "Hello, World!"))
