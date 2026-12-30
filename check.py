"""Check OSHA 300A summary totals and calculate TRIR, DART and LTIR."""

import argparse
import csv
import os
import re
import sys
from pathlib import Path


def check(path):
    for i, row in enumerate(records(path), 2):
        values = [row[k] for k in ("hours", "G", "H", "I", "J", "total")]
        if not all(re.fullmatch("[0-9]{1,14}", v) for v in values) or not int(
            values[0]
        ):
            yield f"Row {i}: expected positive hours and nonnegative whole case counts"
            continue
        hours, g, h, restricted, j, total = map(int, values)
        cases = g + h + restricted + j
        if total != cases:
            yield f"Row {i}: total should be {cases}"
        rate = 200000 / hours
        print(
            f"Row {i}: TRIR={cases * rate:.2f} DART={(h + restricted) * rate:.2f} LTIR={h * rate:.2f}"
        )


def records(path):
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file, strict=True)
        fields = reader.fieldnames
        if not fields or len(set(fields)) != len(fields):
            raise ValueError
        found = False
        for row in reader:
            if None in row or None in row.values():
                raise ValueError
            found = True
            yield row
        if not found:
            raise ValueError


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)

    args = parser.parse_args()
    errors = 0
    try:
        for issue in check(args.path):
            errors += 1
            print("Error:", issue)
    except (OSError, ValueError, csv.Error, KeyError, RecursionError) as error:
        print("Cannot process input:", type(error).__name__)
        errors += 1
    print(f"Findings: {errors}")
    if os.getenv("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
            print(f"errors={errors}", file=output)
    sys.exit(int(bool(errors)))
