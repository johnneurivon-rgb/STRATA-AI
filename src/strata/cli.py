"""Command-line interface for Strata AI."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from strata.text_validator import validate_text_jsonl
from strata.trainer import TextTrainingError, train_text_classifier
from strata.validator import validate_csv


def _write_report(report: Any, report_path: Path | None) -> int:
    payload = report.to_dict() if hasattr(report, "to_dict") else report
    output = json.dumps(payload, indent=2)
    print(output)

    if report_path is not None:
        try:
            report_path.parent.mkdir(parents=True, exist_ok=True)
            report_path.write_text(output + "\n", encoding="utf-8")
        except OSError as exc:
            print(f"Could not write report: {exc}", file=sys.stderr)
            return 2

    is_valid = payload.get("is_valid", True) if isinstance(payload, dict) else True
    return 0 if is_valid else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="strata",
        description="Inspect, validate, and train with AI datasets.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    validate_parser = subparsers.add_parser(
        "validate",
        help="validate a robot trajectory CSV dataset",
    )
    validate_parser.add_argument("dataset", type=Path, help="path to the CSV dataset")
    validate_parser.add_argument(
        "--report",
        type=Path,
        help="optional path for saving the JSON validation report",
    )

    text_parser = subparsers.add_parser(
        "validate-text",
        help="validate a labelled text-classification JSONL dataset",
    )
    text_parser.add_argument("dataset", type=Path, help="path to the JSONL dataset")
    text_parser.add_argument(
        "--report",
        type=Path,
        help="optional path for saving the JSON validation report",
    )
    text_parser.add_argument(
        "--expected-label",
        action="append",
        default=[],
        help="label expected in the dataset; repeat to specify multiple labels",
    )

    train_parser = subparsers.add_parser(
        "train-text",
        help="train and evaluate a lightweight text-classification baseline",
    )
    train_parser.add_argument("dataset", type=Path, help="path to the JSONL dataset")
    train_parser.add_argument(
        "--model-out",
        type=Path,
        default=Path("build/text-classifier.joblib"),
        help="path for the trained model artifact",
    )
    train_parser.add_argument(
        "--report",
        type=Path,
        default=Path("build/training-report.json"),
        help="path for the JSON training and evaluation report",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.command == "validate":
        return _write_report(validate_csv(args.dataset), args.report)

    if args.command == "validate-text":
        report = validate_text_jsonl(args.dataset, expected_labels=args.expected_label)
        return _write_report(report, args.report)

    if args.command == "train-text":
        try:
            report = train_text_classifier(args.dataset, args.model_out)
        except TextTrainingError as exc:
            print(f"Training failed: {exc}", file=sys.stderr)
            return 1
        return _write_report(report, args.report)

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
