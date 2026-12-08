from __future__ import annotations

import csv

from strata.validator import validate_csv


def write_csv(path, headers, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(headers)
        writer.writerows(rows)


def issue_codes(report):
    return {issue.code for issue in report.issues}


def test_valid_dataset_passes_and_counts_trajectories(tmp_path):
    path = tmp_path / "valid.csv"
    write_csv(
        path,
        ["trajectory_id", "timestamp_s", "joint_position_1", "gripper_position"],
        [
            ["pick-001", "0.0", "0.1", "0.0"],
            ["pick-001", "0.1", "0.2", "0.0"],
            ["place-001", "0.0", "-0.1", "1.0"],
        ],
    )

    report = validate_csv(path)

    assert report.is_valid
    assert report.rows_checked == 3
    assert report.trajectories_checked == 2
    assert report.to_dict()["schema_version"] == "1.0"


def test_missing_required_column_is_reported(tmp_path):
    path = tmp_path / "missing.csv"
    write_csv(path, ["timestamp_s", "joint_position_1"], [["0.0", "0.2"]])

    report = validate_csv(path)

    assert not report.is_valid
    assert "missing_required_column" in issue_codes(report)


def test_non_increasing_timestamp_is_reported(tmp_path):
    path = tmp_path / "time.csv"
    write_csv(
        path,
        ["trajectory_id", "timestamp_s", "joint_position_1"],
        [["a", "0.0", "0.1"], ["a", "0.0", "0.2"], ["a", "0.2", "0.3"]],
    )

    report = validate_csv(path)

    assert "non_monotonic_timestamp" in issue_codes(report)


def test_invalid_numeric_measurement_is_reported(tmp_path):
    path = tmp_path / "measurement.csv"
    write_csv(
        path,
        ["trajectory_id", "timestamp_s", "joint_position_1"],
        [["a", "0.0", "nan"]],
    )

    report = validate_csv(path)

    assert "invalid_measurement" in issue_codes(report)


def test_negative_timestamp_is_reported(tmp_path):
    path = tmp_path / "negative-time.csv"
    write_csv(
        path,
        ["trajectory_id", "timestamp_s", "joint_position_1"],
        [["a", "-0.1", "0.2"]],
    )

    report = validate_csv(path)

    assert "negative_timestamp" in issue_codes(report)


def test_empty_dataset_is_reported(tmp_path):
    path = tmp_path / "empty.csv"
    write_csv(path, ["trajectory_id", "timestamp_s", "joint_position_1"], [])

    report = validate_csv(path)

    assert "empty_dataset" in issue_codes(report)


def test_extra_values_in_row_are_reported(tmp_path):
    path = tmp_path / "extra.csv"
    write_csv(
        path,
        ["trajectory_id", "timestamp_s", "joint_position_1"],
        [["a", "0.0", "0.2", "unexpected"]],
    )

    report = validate_csv(path)

    assert "extra_values" in issue_codes(report)


def test_file_that_does_not_exist_returns_report(tmp_path):
    report = validate_csv(tmp_path / "does-not-exist.csv")

    assert not report.is_valid
    assert "file_read_error" in issue_codes(report)
