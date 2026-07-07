"""Print one column from a CSV file. Usage: column.py FILE INDEX."""

import csv
import sys


def column(path, idx):
    out = []
    with open(path, newline="") as fh:
        for row in csv.reader(fh):
            if len(row) > idx:
                out.append(row[idx])
    return out


if __name__ == "__main__":
    path = sys.argv[1]
    i = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    print("\n".join(column(path, i)))
