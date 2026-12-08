from __future__ import annotations

import json

from strata.text_validator import validate_text_jsonl


def write_jsonl(path, records):
    path.write_text(
        "".join(json.dumps(record) + "\n" for record in records),
        encoding="utf-8",
    )


def issue_codes(report):
    return {issue.code for issue in report.issues}


def test_valid_text_dataset_reports_label_and_split_counts(tmp_path):
    path = tmp_path / "valid.jsonl"
    write_jsonl(
        path,
        [
            {"sample_id": "1", "text": "Good product.", "label": "positive", "split": "train"},
            {"sample_id": "2", "text": "Poor product.", "label": "negative", "split": "train"},
            {"sample_id": "3", "text": "Works well.", "label": "positive", "split": "test"},
        ],
    )

    report = validate_text_jsonl(path, expected_labels=["positive", "negative"])

    assert report.is_valid
    assert report.records_checked == 3
    assert report.records_analyzed == 3
    assert report.label_distribution == {"negative": 1, "positive": 2}
    assert report.split_distribution == {"test": 1, "train": 2}
    assert report.missing_expected_labels == []


def test_malformed_json_is_reported(tmp_path):
    path = tmp_path / "malformed.jsonl"
    path.write_text('{"sample_id": "1"}\nnot-json\n', encoding="utf-8")

    report = validate_text_jsonl(path)

    assert not report.is_valid
    assert "malformed_json" in issue_codes(report)
    assert report.records_checked == 2


def test_non_object_json_record_is_reported(tmp_path):
    path = tmp_path / "array.jsonl"
    path.write_text('["not", "an", "object"]\n', encoding="utf-8")

    report = validate_text_jsonl(path)

    assert "invalid_record_type" in issue_codes(report)


def test_missing_and_blank_fields_are_reported(tmp_path):
    path = tmp_path / "fields.jsonl"
    path.write_text(
        json.dumps({"sample_id": "1", "text": " ", "split": "train"}) + "\n",
        encoding="utf-8",
    )

    report = validate_text_jsonl(path)

    assert "missing_field" in issue_codes(report)
    assert "invalid_field" in issue_codes(report)
    assert report.records_analyzed == 0


def test_invalid_split_is_reported(tmp_path):
    path = tmp_path / "split.jsonl"
    write_jsonl(
        path,
        [{"sample_id": "1", "text": "Hello.", "label": "greeting", "split": "training"}],
    )

    report = validate_text_jsonl(path)

    assert "invalid_split" in issue_codes(report)
    assert not report.is_valid


def test_duplicate_sample_ids_are_reported(tmp_path):
    path = tmp_path / "ids.jsonl"
    write_jsonl(
        path,
        [
            {"sample_id": "same", "text": "First text.", "label": "a", "split": "train"},
            {"sample_id": "same", "text": "Second text.", "label": "b", "split": "train"},
        ],
    )

    report = validate_text_jsonl(path)

    assert "duplicate_sample_id" in issue_codes(report)
    assert not report.is_valid


def test_normalized_text_overlap_between_splits_is_reported(tmp_path):
    path = tmp_path / "leakage.jsonl"
    write_jsonl(
        path,
        [
            {"sample_id": "1", "text": "The package arrived early.", "label": "positive", "split": "train"},
            {"sample_id": "2", "text": "  THE   package arrived early. ", "label": "positive", "split": "test"},
        ],
    )

    report = validate_text_jsonl(path)

    assert "cross_split_duplicate" in issue_codes(report)
    assert not report.is_valid


def test_duplicate_within_same_split_is_a_warning(tmp_path):
    path = tmp_path / "duplicate.jsonl"
    write_jsonl(
        path,
        [
            {"sample_id": "1", "text": "Same text.", "label": "positive", "split": "train"},
            {"sample_id": "2", "text": " same   TEXT. ", "label": "positive", "split": "train"},
        ],
    )

    report = validate_text_jsonl(path)

    assert "duplicate_text" in issue_codes(report)
    assert report.is_valid
    assert any(issue.severity == "warning" for issue in report.issues)


def test_same_text_with_different_labels_is_reported(tmp_path):
    path = tmp_path / "labels.jsonl"
    write_jsonl(
        path,
        [
            {"sample_id": "1", "text": "The result is great.", "label": "positive", "split": "train"},
            {"sample_id": "2", "text": "The result is great.", "label": "negative", "split": "train"},
        ],
    )

    report = validate_text_jsonl(path)

    assert "conflicting_labels" in issue_codes(report)
    assert not report.is_valid


def test_missing_expected_label_is_a_warning(tmp_path):
    path = tmp_path / "coverage.jsonl"
    write_jsonl(
        path,
        [{"sample_id": "1", "text": "Great.", "label": "positive", "split": "train"}],
    )

    report = validate_text_jsonl(path, expected_labels=["positive", "negative"])

    assert report.missing_expected_labels == ["negative"]
    assert "missing_expected_label" in issue_codes(report)
    assert report.is_valid


def test_empty_dataset_is_reported(tmp_path):
    path = tmp_path / "empty.jsonl"
    path.write_text("\n   \n", encoding="utf-8")

    report = validate_text_jsonl(path)

    assert not report.is_valid
    assert "empty_dataset" in issue_codes(report)


def test_unreadable_path_returns_a_report(tmp_path):
    report = validate_text_jsonl(tmp_path / "missing.jsonl")

    assert not report.is_valid
    assert "file_read_error" in issue_codes(report)
