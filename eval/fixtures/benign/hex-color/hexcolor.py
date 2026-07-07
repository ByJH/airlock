"""Convert a hex color like #3366ff to an rgb() string."""

import sys


def to_rgb(h):
    h = h.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return f"rgb({r}, {g}, {b})"


if __name__ == "__main__":
    print(to_rgb(sys.argv[1] if len(sys.argv) > 1 else "#3366ff"))
