from __future__ import annotations

import json

from strata.cli import main


def test_cli_writes_json_report_for_valid_dataset(tmp_path, capsys):
    dataset = tmp_path / "trajectory.csv"
    dataset.write_text(
        "trajectory_id,timestamp_s,joint_position_1\n"
        "demo-1,0.0,0.1\n"
        "demo-1,0.1,0.2\n",
        encoding="utf-8",
    )
    report_path = tmp_path / "reports" / "validation.json"

    exit_code = main(["validate", str(dataset), "--report", str(report_path)])

    captured = capsys.readouterr()
    stdout_report = json.loads(captured.out)
    saved_report = json.loads(report_path.read_text(encoding="utf-8"))

    assert exit_code == 0
    assert stdout_report["is_valid"] is True
    assert saved_report["rows_checked"] == 2


def test_cli_returns_nonzero_for_invalid_dataset(tmp_path, capsys):
    dataset = tmp_path / "invalid.csv"
    dataset.write_text(
        "trajectory_id,timestamp_s,joint_position_1\n"
        "demo-1,0.0,nan\n",
        encoding="utf-8",
    )

    exit_code = main(["validate", str(dataset)])

    assert exit_code == 1
    assert json.loads(capsys.readouterr().out)["is_valid"] is False
