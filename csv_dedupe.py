#!/usr/bin/env python3
"""Deduplicate CSV rows by all columns or a specified subset of keys."""

import argparse
import csv
import sys
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Deduplicate CSV rows while preserving first occurrence order."
    )
    parser.add_argument("file", nargs="?", default="-", help="Input CSV file (default: stdin).")
    parser.add_argument("-k", "--keys", help="Comma-separated column names to deduplicate on.")
    parser.add_argument("--keep-last", action="store_true", help="Keep the last duplicate instead of the first.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    stream = sys.stdin if args.file == "-" else Path(args.file).open(newline="", encoding="utf-8")
    try:
        reader = csv.DictReader(stream)
        if not reader.fieldnames:
            print("Error: CSV input has no header row.", file=sys.stderr)
            return 1
        key_cols = [k.strip() for k in args.keys.split(",") if k.strip()] if args.keys else list(reader.fieldnames)
        rows = list(reader)
        if args.keep_last:
            seen = set()
            kept = []
            for row in reversed(rows):
                key = tuple(row.get(c, "") for c in key_cols)
                if key not in seen:
                    seen.add(key)
                    kept.append(row)
            kept.reverse()
        else:
            seen = set()
            kept = []
            for row in rows:
                key = tuple(row.get(c, "") for c in key_cols)
                if key not in seen:
                    seen.add(key)
                    kept.append(row)

        writer = csv.DictWriter(sys.stdout, fieldnames=reader.fieldnames)
        writer.writeheader()
        writer.writerows(kept)
    finally:
        if stream is not sys.stdin:
            stream.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
