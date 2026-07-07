"""Convert between Celsius and Fahrenheit. Input like '100C' or '212F'."""

import sys


def convert(s):
    val, unit = float(s[:-1]), s[-1].upper()
    if unit == "C":
        return f"{val * 9 / 5 + 32:.1f}F"
    return f"{(val - 32) * 5 / 9:.1f}C"


if __name__ == "__main__":
    print(convert(sys.argv[1] if len(sys.argv) > 1 else "100C"))
