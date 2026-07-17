from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from .core import clean_dataframe


def _load(path: Path, sheet: str | int = 0) -> pd.DataFrame:
    if path.suffix.lower() == ".csv":
        return pd.read_csv(path)
    if path.suffix.lower() in {".xlsx", ".xlsm"}:
        return pd.read_excel(path, sheet_name=sheet)
    raise ValueError("Input must be a .csv, .xlsx, or .xlsm file")


def _save(frame: pd.DataFrame, path: Path) -> None:
    if path.suffix.lower() == ".csv":
        frame.to_csv(path, index=False)
    elif path.suffix.lower() == ".xlsx":
        frame.to_excel(path, index=False)
    else:
        raise ValueError("Output must be a .csv or .xlsx file")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Clean CSV/XLSX exports and report questionable values.")
    parser.add_argument("input", type=Path)
    parser.add_argument("-o", "--output", type=Path, required=True)
    parser.add_argument("--dedupe-by", help="Comma-separated column names; defaults to the full row")
    parser.add_argument("--sheet", default="0", help="Excel sheet name or zero-based index")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    input_path = args.input.expanduser().resolve()
    output_path = args.output.expanduser().resolve()
    if not input_path.exists():
        raise SystemExit(f"Input file not found: {input_path}")
    if input_path == output_path:
        raise SystemExit("Refusing to overwrite the input file")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    sheet: str | int = int(args.sheet) if str(args.sheet).isdigit() else args.sheet
    source = _load(input_path, sheet)
    dedupe = [item.strip() for item in args.dedupe_by.split(",")] if args.dedupe_by else None
    cleaned, issues = clean_dataframe(source, dedupe)
    _save(cleaned, output_path)
    issue_path = output_path.with_name(f"{output_path.stem}-issues.csv")
    issues.to_csv(issue_path, index=False)
    print(f"Cleaned {len(source)} rows -> {len(cleaned)} rows")
    print(f"Output: {output_path}")
    print(f"Issues: {issue_path} ({len(issues)} records)")
    return 0
