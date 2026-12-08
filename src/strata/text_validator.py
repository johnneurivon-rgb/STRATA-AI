"""Validation for labelled text-classification datasets stored as JSONL."""

from __future__ import annotations

import json
import unicodedata
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


REQUIRED_FIELDS = ("sample_id", "text", "label", "split")
ALLOWED_SPLITS = ("train", "validation", "test")
CHECKS_PERFORMED = (
    "valid_jsonl_records",
    "required_non_empty_string_fields",
    "unique_sample_ids",
    "duplicate_normalized_text",
    "conflicting_labels_for_same_text",
    "exact_text_overlap_between_splits",
    "expected_label_presence",
)


@dataclass(frozen=True)
class TextValidationIssue:
    """One finding from a text dataset validation run."""

    code: str
    severity: str
    message: str
    line: int | None = None
    sample_id: str | None = None
    field: str | None = None


@dataclass
class TextValidationReport:
    """Summary and findings for one JSONL text dataset."""

    dataset: str
    records_checked: int
    records_analyzed: int
    label_distribution: dict[str, int]
    split_distribution: dict[str, int]
    missing_expected_labels: list[str]
    issues: list[TextValidationIssue]

    @property
    def is_valid(self) -> bool:
        """Warnings are informative; only errors make the report invalid."""
        return not any(issue.severity == "error" for issue in self.issues)

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": "1.0",
            "dataset": self.dataset,
            "is_valid": self.is_valid,
            "records_checked": self.records_checked,
            "records_analyzed": self.records_analyzed,
            "label_distribution": self.label_distribution,
            "split_distribution": self.split_distribution,
            "missing_expected_labels": self.missing_expected_labels,
            "checks_performed": list(CHECKS_PERFORMED),
            "issue_count": len(self.issues),
            "issues": [asdict(issue) for issue in self.issues],
        }


def _normalize_text(value: str) -> str:
    """Normalize Unicode, case, and whitespace for exact-match comparisons."""
    normalized = unicodedata.normalize("NFKC", value).casefold()
    return " ".join(normalized.split())


def validate_text_jsonl(
    dataset_path: str | Path,
    expected_labels: list[str] | tuple[str, ...] | None = None,
) -> TextValidationReport:
    """Validate a labelled text-classification JSONL dataset.

    Each non-empty line must be a JSON object with non-empty string fields:
    sample_id, text, label, and split. Splits are train, validation, or test.

    Duplicate detection uses normalized exact text only. It does not detect
    semantic paraphrases or prove that a dataset is free from all leakage.
    """

    path = Path(dataset_path)
    issues: list[TextValidationIssue] = []
    records_checked = 0
    records_analyzed = 0
    label_counts: Counter[str] = Counter()
    split_counts: Counter[str] = Counter()
    seen_ids: dict[str, int] = {}
    seen_text: dict[str, dict[str, Any]] = {}
    read_succeeded = False

    expected = sorted({item.strip() for item in (expected_labels or []) if item.strip()})
    expected_set = set(expected)

    def add_issue(
        code: str,
        severity: str,
        message: str,
        *,
        line: int | None = None,
        sample_id: str | None = None,
        field: str | None = None,
    ) -> None:
        issues.append(
            TextValidationIssue(
                code=code,
                severity=severity,
                message=message,
                line=line,
                sample_id=sample_id,
                field=field,
            )
        )

    try:
        with path.open("r", encoding="utf-8-sig") as stream:
            for line_number, raw_line in enumerate(stream, start=1):
                if not raw_line.strip():
                    continue

                records_checked += 1
                try:
                    record = json.loads(raw_line)
                except json.JSONDecodeError as exc:
                    add_issue(
                        "malformed_json",
                        "error",
                        f"Line is not valid JSON: {exc.msg}.",
                        line=line_number,
                    )
                    continue

                if not isinstance(record, dict):
                    add_issue(
                        "invalid_record_type",
                        "error",
                        "Each JSONL line must contain a JSON object.",
                        line=line_number,
                    )
                    continue

                values: dict[str, str] = {}
                record_valid = True

                for field in REQUIRED_FIELDS:
                    if field not in record:
                        add_issue(
                            "missing_field",
                            "error",
                            f"Required field {field!r} is missing.",
                            line=line_number,
                            field=field,
                        )
                        record_valid = False
                        continue

                    value = record[field]
                    if not isinstance(value, str) or not value.strip():
                        add_issue(
                            "invalid_field",
                            "error",
                            f"Field {field!r} must be a non-empty string.",
                            line=line_number,
                            field=field,
                        )
                        record_valid = False
                        continue

                    values[field] = value.strip()

                if "split" in values and values["split"] not in ALLOWED_SPLITS:
                    add_issue(
                        "invalid_split",
                        "error",
                        f"split must be one of: {', '.join(ALLOWED_SPLITS)}.",
                        line=line_number,
                        sample_id=values.get("sample_id"),
                        field="split",
                    )
                    record_valid = False

                if not record_valid:
                    continue

                records_analyzed += 1
                sample_id = values["sample_id"]
                text = values["text"]
                label = values["label"]
                split = values["split"]

                if sample_id in seen_ids:
                    add_issue(
                        "duplicate_sample_id",
                        "error",
                        f"sample_id was already used on line {seen_ids[sample_id]}.",
                        line=line_number,
                        sample_id=sample_id,
                        field="sample_id",
                    )
                else:
                    seen_ids[sample_id] = line_number

                label_counts[label] += 1
                split_counts[split] += 1

                normalized_text = _normalize_text(text)
                previous = seen_text.get(normalized_text)

                if previous is not None:
                    if previous["split"] != split:
                        add_issue(
                            "cross_split_duplicate",
                            "error",
                            (
                                "Normalized text also appears in the "
                                f"{previous['split']!r} split on line {previous['line']}."
                            ),
                            line=line_number,
                            sample_id=sample_id,
                            field="text",
                        )

                    if previous["label"] != label:
                        add_issue(
                            "conflicting_labels",
                            "error",
                            (
                                "The same normalized text has a different label "
                                f"from line {previous['line']}."
                            ),
                            line=line_number,
                            sample_id=sample_id,
                            field="label",
                        )

                    if previous["split"] == split and previous["label"] == label:
                        add_issue(
                            "duplicate_text",
                            "warning",
                            (
                                "Normalized text is duplicated within the same "
                                f"split; first seen on line {previous['line']}."
                            ),
                            line=line_number,
                            sample_id=sample_id,
                            field="text",
                        )
                else:
                    seen_text[normalized_text] = {
                        "line": line_number,
                        "sample_id": sample_id,
                        "label": label,
                        "split": split,
                    }

        read_succeeded = True

    except (OSError, UnicodeError) as exc:
        add_issue("file_read_error", "error", f"Could not read JSONL file: {exc}.")

    if read_succeeded and records_checked == 0:
        add_issue("empty_dataset", "error", "The JSONL file contains no non-empty records.")

    present_labels = set(label_counts)
    missing_expected = sorted(expected_set - present_labels)
    for label in missing_expected:
        add_issue(
            "missing_expected_label",
            "warning",
            f"Expected label {label!r} does not appear in this dataset.",
            field="label",
        )

    return TextValidationReport(
        dataset=str(path),
        records_checked=records_checked,
        records_analyzed=records_analyzed,
        label_distribution=dict(sorted(label_counts.items())),
        split_distribution=dict(sorted(split_counts.items())),
        missing_expected_labels=missing_expected,
        issues=issues,
    )
