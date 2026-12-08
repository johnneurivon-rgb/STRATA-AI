"""Deterministic validation for Strata's first trajectory CSV format."""

from __future__ import annotations

import csv
import math
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


REQUIRED_COLUMNS = ("trajectory_id", "timestamp_s")
CHECKS_PERFORMED = (
    "required_columns",
    "non_empty_trajectory_ids",
    "finite_non_negative_timestamps",
    "strictly_increasing_timestamps_per_trajectory",
    "finite_numeric_measurements",
)


@dataclass(frozen=True)
class ValidationIssue:
    """One actionable finding produced by the validator."""

    code: str
    severity: str
    message: str
    line: int | None = None
    trajectory_id: str | None = None
    column: str | None = None


@dataclass
class ValidationReport:
    """Machine-readable summary of a dataset validation run."""

    dataset: str
    rows_checked: int
    trajectories_checked: int
    issues: list[ValidationIssue]

    @property
    def is_valid(self) -> bool:
        return not any(issue.severity == "error" for issue in self.issues)

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": "1.0",
            "dataset": self.dataset,
            "is_valid": self.is_valid,
            "rows_checked": self.rows_checked,
            "trajectories_checked": self.trajectories_checked,
            "checks_performed": list(CHECKS_PERFORMED),
            "issue_count": len(self.issues),
            "issues": [asdict(issue) for issue in self.issues],
        }


def validate_csv(dataset_path: str | Path) -> ValidationReport:
    """Validate structure and basic temporal/numeric integrity of a CSV.

    The first format requires trajectory_id and timestamp_s columns. Every
    other column is treated as a numeric measurement. This validator does not
    infer robot geometry, enforce joint limits, or prove physical realism;
    those require additional robot-specific metadata and checks.
    """

    path = Path(dataset_path)
    issues: list[ValidationIssue] = []
    rows_checked = 0
    trajectory_ids: set[str] = set()
    previous_timestamps: dict[str, float] = {}

    def add_issue(
        code: str,
        message: str,
        *,
        line: int | None = None,
        trajectory_id: str | None = None,
        column: str | None = None,
    ) -> None:
        issues.append(
            ValidationIssue(
                code=code,
                severity="error",
                message=message,
                line=line,
                trajectory_id=trajectory_id,
                column=column,
            )
        )

    try:
        with path.open("r", encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream)
            fieldnames = reader.fieldnames

            if not fieldnames:
                add_issue("missing_header", "The CSV file is empty or has no header row.")
                return ValidationReport(str(path), 0, 0, issues)

            duplicate_columns = sorted(
                {name for name in fieldnames if fieldnames.count(name) > 1}
            )
            if duplicate_columns:
                for name in duplicate_columns:
                    add_issue(
                        "duplicate_column",
                        f"Column name {name!r} appears more than once.",
                        column=name,
                    )
                return ValidationReport(str(path), 0, 0, issues)

            missing_columns = [name for name in REQUIRED_COLUMNS if name not in fieldnames]
            if missing_columns:
                for name in missing_columns:
                    add_issue(
                        "missing_required_column",
                        f"Required column {name!r} is missing.",
                        column=name,
                    )
                return ValidationReport(str(path), 0, 0, issues)

            measurement_columns = [
                name for name in fieldnames if name not in REQUIRED_COLUMNS
            ]
            if not measurement_columns:
                add_issue(
                    "missing_measurements",
                    "Add at least one numeric measurement column, such as joint_position_1.",
                )
                return ValidationReport(str(path), 0, 0, issues)

            for row in reader:
                rows_checked += 1
                line_number = reader.line_num

                if None in row:
                    add_issue(
                        "extra_values",
                        "This row contains more values than the header defines.",
                        line=line_number,
                    )

                raw_id = row.get("trajectory_id")
                trajectory_id = raw_id.strip() if isinstance(raw_id, str) else ""
                if not trajectory_id:
                    add_issue(
                        "empty_trajectory_id",
                        "trajectory_id must be a non-empty string.",
                        line=line_number,
                        column="trajectory_id",
                    )
                else:
                    trajectory_ids.add(trajectory_id)

                raw_timestamp = row.get("timestamp_s")
                timestamp: float | None = None
                try:
                    if raw_timestamp is None or not raw_timestamp.strip():
                        raise ValueError
                    timestamp = float(raw_timestamp)
                    if not math.isfinite(timestamp):
                        raise ValueError
                    if timestamp < 0:
                        add_issue(
                            "negative_timestamp",
                            "timestamp_s must be zero or greater.",
                            line=line_number,
                            trajectory_id=trajectory_id or None,
                            column="timestamp_s",
                        )
                        timestamp = None
                except ValueError:
                    add_issue(
                        "invalid_timestamp",
                        "timestamp_s must contain a finite numeric value.",
                        line=line_number,
                        trajectory_id=trajectory_id or None,
                        column="timestamp_s",
                    )

                if trajectory_id and timestamp is not None:
                    previous = previous_timestamps.get(trajectory_id)
                    if previous is not None and timestamp <= previous:
                        add_issue(
                            "non_monotonic_timestamp",
                            "Timestamps must strictly increase within each trajectory.",
                            line=line_number,
                            trajectory_id=trajectory_id,
                            column="timestamp_s",
                        )
                    previous_timestamps[trajectory_id] = timestamp

                for column in measurement_columns:
                    raw_value = row.get(column)
                    try:
                        if raw_value is None or not raw_value.strip():
                            raise ValueError
                        value = float(raw_value)
                        if not math.isfinite(value):
                            raise ValueError
                    except ValueError:
                        add_issue(
                            "invalid_measurement",
                            f"Measurement in column {column!r} must be finite and numeric.",
                            line=line_number,
                            trajectory_id=trajectory_id or None,
                            column=column,
                        )

            if rows_checked == 0:
                add_issue("empty_dataset", "The CSV has a header but contains no data rows.")

    except (OSError, UnicodeError, csv.Error) as exc:
        add_issue("file_read_error", f"Could not read CSV file: {exc}")

    return ValidationReport(
        dataset=str(path),
        rows_checked=rows_checked,
        trajectories_checked=len(trajectory_ids),
        issues=issues,
    )
