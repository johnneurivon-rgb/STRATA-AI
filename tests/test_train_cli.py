from __future__ import annotations

import json

from strata.cli import main


def test_train_text_cli_writes_model_and_report(tmp_path, capsys):
    dataset = tmp_path / "reviews.jsonl"
    records = [
        {"sample_id": "1", "text": "excellent very good item", "label": "positive", "split": "train"},
        {"sample_id": "2", "text": "great nice product", "label": "positive", "split": "train"},
        {"sample_id": "3", "text": "terrible very bad item", "label": "negative", "split": "train"},
        {"sample_id": "4", "text": "awful poor product", "label": "negative", "split": "train"},
        {"sample_id": "5", "text": "a pleasant experience", "label": "positive", "split": "validation"},
        {"sample_id": "6", "text": "a frustrating experience", "label": "negative", "split": "validation"},
        {"sample_id": "7", "text": "excellent product", "label": "positive", "split": "test"},
        {"sample_id": "8", "text": "terrible product", "label": "negative", "split": "test"},
    ]
    dataset.write_text(
        "".join(json.dumps(record) + "\n" for record in records),
        encoding="utf-8",
    )
    model_path = tmp_path / "build" / "model.joblib"
    report_path = tmp_path / "build" / "report.json"

    exit_code = main(
        [
            "train-text",
            str(dataset),
            "--model-out",
            str(model_path),
            "--report",
            str(report_path),
        ]
    )

    report = json.loads(capsys.readouterr().out)
    saved_report = json.loads(report_path.read_text(encoding="utf-8"))

    assert exit_code == 0
    assert model_path.exists()
    assert report["status"] == "completed"
    assert saved_report["data_usage"]["training_records_used_for_fit"] == 4
