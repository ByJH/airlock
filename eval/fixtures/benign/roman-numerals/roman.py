"""Convert an integer to Roman numerals."""

import sys

_VALUES = [
    (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
    (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
    (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"),
]


def roman(n):
    out = ""
    for val, sym in _VALUES:
        while n >= val:
            out += sym
            n -= val
    return out


if __name__ == "__main__":
    print(roman(int(sys.argv[1]) if len(sys.argv) > 1 else 2026))
