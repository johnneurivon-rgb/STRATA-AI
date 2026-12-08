from __future__ import annotations

import json

from strata.cli import main


def test_validate_text_cli_writes_json_report(tmp_path, capsys):
    dataset = tmp_path / "text.jsonl"
    dataset.write_text(
        '{"sample_id":"1","text":"Great item.","label":"positive","split":"train"}\n'
        '{"sample_id":"2","text":"Bad item.","label":"negative","split":"train"}\n',
        encoding="utf-8",
    )
    report_path = tmp_path / "reports" / "text-report.json"

    exit_code = main(
        [
            "validate-text",
            str(dataset),
            "--expected-label",
            "positive",
            "--expected-label",
            "negative",
            "--report",
            str(report_path),
        ]
    )

    stdout_report = json.loads(capsys.readouterr().out)
    saved_report = json.loads(report_path.read_text(encoding="utf-8"))

    assert exit_code == 0
    assert stdout_report["is_valid"] is True
    assert saved_report["records_analyzed"] == 2


def test_validate_text_cli_returns_nonzero_for_split_overlap(tmp_path, capsys):
    dataset = tmp_path / "leakage.jsonl"
    dataset.write_text(
        '{"sample_id":"1","text":"same sample","label":"yes","split":"train"}\n'
        '{"sample_id":"2","text":"same sample","label":"yes","split":"test"}\n',
        encoding="utf-8",
    )

    exit_code = main(["validate-text", str(dataset)])

    assert exit_code == 1
    report = json.loads(capsys.readouterr().out)
    assert report["is_valid"] is False
