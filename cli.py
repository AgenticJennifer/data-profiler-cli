#!/usr/bin/env python3
"""
data-profiler-cli: point it at a CSV, get a structured profiling report.

Usage:
    python cli.py data.csv
    python cli.py data.csv --out report.md
    python cli.py data.csv --json report.json
"""

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

from profiler import build_report, render_markdown


def main():
    parser = argparse.ArgumentParser(description="Profile a CSV: structure, columns, quality, schema doc.")
    parser.add_argument("csv_path", type=str, help="Path to the CSV file to profile.")
    parser.add_argument("--out", type=str, default=None, help="Write the Markdown report to this path instead of stdout.")
    parser.add_argument("--json", type=str, default=None, help="Also write the raw JSON report to this path.")
    args = parser.parse_args()

    path = Path(args.csv_path)
    if not path.exists():
        print(f"Error: {path} does not exist.", file=sys.stderr)
        sys.exit(1)

    # keep_default_na=False so placeholder strings like "N/A", "tbd", "unknown"
    # survive as literal strings instead of being silently converted to NaN —
    # the quality phase is specifically built to catch these, so the loader
    # can't be allowed to erase the evidence before it gets there.
    df = pd.read_csv(path, keep_default_na=False, na_values=[""])
    report = build_report(df, source_name=path.name)
    markdown = render_markdown(report["structural"], report["columns"], report["quality"], source_name=path.name)

    if args.json:
        Path(args.json).write_text(json.dumps(report, indent=2))
        print(f"JSON report written to {args.json}", file=sys.stderr)

    if args.out:
        Path(args.out).write_text(markdown)
        print(f"Markdown report written to {args.out}", file=sys.stderr)
    else:
        print(markdown)


if __name__ == "__main__":
    main()
