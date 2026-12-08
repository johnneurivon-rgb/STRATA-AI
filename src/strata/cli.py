"""Command-line interface for Strata AI."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from strata.validator import validate_csv


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="strata",
        description="Inspect robot trajectory datasets.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    validate_parser = subparsers.add_parser(
        "validate",
        help="validate a trajectory CSV dataset",
    )
    validate_parser.add_argument("dataset", type=Path, help="path to the CSV dataset")
    validate_parser.add_argument(
        "--report",
        type=Path,
        help="optional path for saving the JSON validation report",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.command == "validate":
        report = validate_csv(args.dataset)
        output = json.dumps(report.to_dict(), indent=2)
        print(output)

        if args.report is not None:
            try:
                args.report.parent.mkdir(parents=True, exist_ok=True)
                args.report.write_text(output + "\n", encoding="utf-8")
            except OSError as exc:
                print(f"Could not write report: {exc}", file=sys.stderr)
                return 2

        return 0 if report.is_valid else 1

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
