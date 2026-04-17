import argparse
import os
import sys
from typing import List, Optional

import pandas as pd


def _parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Concatenate multiple CSV files and save to a specified path."
    )
    p.add_argument(
        "-i",
        "--input",
        dest="inputs",
        action="append",
        required=True,
        help="Input CSV path. Repeat this flag to provide multiple files. Example: -i a.csv -i b.csv",
    )
    p.add_argument(
        "-o",
        "--output",
        required=True,
        help="Output CSV path (including filename). Example: /tmp/merged.csv",
    )
    p.add_argument(
        "--axis",
        choices=["rows", "cols"],
        default="rows",
        help="Concatenate by rows (default) or columns.",
    )
    p.add_argument(
        "--encoding",
        default=None,
        help="CSV encoding passed to pandas.read_csv (optional).",
    )
    p.add_argument(
        "--sep",
        default=",",
        help="CSV separator passed to pandas.read_csv (default: ,).",
    )
    p.add_argument(
        "--dedup",
        action="store_true",
        help="Drop duplicate rows after concatenation (rows mode only).",
    )
    return p.parse_args(argv)


def _read_csv(path: str, *, encoding: Optional[str], sep: str) -> pd.DataFrame:
    if not os.path.exists(path):
        raise FileNotFoundError(f"Input file not found: {path}")
    return pd.read_csv(path, encoding=encoding, sep=sep)


def main(argv: Optional[List[str]] = None) -> int:
    args = _parse_args(argv)
    if len(args.inputs) < 2:
        raise ValueError("Please provide at least two --input files.")

    dfs = [_read_csv(p, encoding=args.encoding, sep=args.sep) for p in args.inputs]

    if args.axis == "rows":
        merged = pd.concat(dfs, ignore_index=True)
        if args.dedup:
            merged = merged.drop_duplicates(ignore_index=True)
    else:
        merged = pd.concat(dfs, axis=1)

    out_dir = os.path.dirname(os.path.abspath(args.output))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    merged.to_csv(args.output, index=False)

    print(
        f"Saved: {args.output}\n"
        f"inputs: {len(args.inputs)}  axis: {args.axis}  rows: {len(merged)}  cols: {merged.shape[1]}"
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        raise SystemExit(2)
