from __future__ import annotations

import json

import pytest

from strata.trainer import TextTrainingError, train_text_classifier


def make_dataset(path, records):
    path.write_text(
        "".join(json.dumps(record) + "\n" for record in records),
        encoding="utf-8",
    )


def sample_records():
    return [
        {"sample_id": "tr-1", "text": "excellent wonderful product", "label": "positive", "split": "train"},
        {"sample_id": "tr-2", "text": "great amazing purchase", "label": "positive", "split": "train"},
        {"sample_id": "tr-3", "text": "love this excellent item", "label": "positive", "split": "train"},
        {"sample_id": "tr-4", "text": "fantastic useful product", "label": "positive", "split": "train"},
        {"sample_id": "tr-5", "text": "terrible awful product", "label": "negative", "split": "train"},
        {"sample_id": "tr-6", "text": "bad disappointing purchase", "label": "negative", "split": "train"},
        {"sample_id": "tr-7", "text": "hate this terrible item", "label": "negative", "split": "train"},
        {"sample_id": "tr-8", "text": "horrible useless product", "label": "negative", "split": "train"},
        {"sample_id": "va-1", "text": "a pleasant buying experience", "label": "positive", "split": "validation"},
        {"sample_id": "va-2", "text": "a frustrating buying experience", "label": "negative", "split": "validation"},
        {"sample_id": "te-1", "text": "excellent purchase", "label": "positive", "split": "test"},
        {"sample_id": "te-2", "text": "awful item", "label": "negative", "split": "test"},
    ]


def test_trains_saves_model_and_keeps_validation_split_out(tmp_path):
    dataset = tmp_path / "reviews.jsonl"
    model_path = tmp_path / "models" / "baseline.joblib"
    make_dataset(dataset, sample_records())

    report = train_text_classifier(dataset, model_path)

    assert model_path.exists()
    assert report["status"] == "completed"
    assert report["data_usage"]["training_records_used_for_fit"] == 8
    assert report["data_usage"]["validation_records_held_out"] == 2
    assert report["data_usage"]["test_records_used_for_evaluation"] == 2
    assert 0.0 <= report["evaluation"]["accuracy"] <= 1.0
    assert 0.0 <= report["evaluation"]["macro_f1"] <= 1.0


def test_rejects_dataset_with_cross_split_duplicate(tmp_path):
    dataset = tmp_path / "leakage.jsonl"
    records = sample_records()
    records[10]["text"] = records[0]["text"]
    make_dataset(dataset, records)

    with pytest.raises(TextTrainingError, match="Dataset validation failed"):
        train_text_classifier(dataset, tmp_path / "model.joblib")


def test_rejects_training_data_with_only_one_class(tmp_path):
    dataset = tmp_path / "one-class.jsonl"
    records = sample_records()
    for record in records:
        if record["split"] == "train":
            record["label"] = "positive"
    make_dataset(dataset, records)

    with pytest.raises(TextTrainingError, match="at least two distinct labels"):
        train_text_classifier(dataset, tmp_path / "model.joblib")


def test_rejects_test_label_not_seen_in_training(tmp_path):
    dataset = tmp_path / "unknown-test-label.jsonl"
    records = sample_records()
    records[-1]["label"] = "neutral"
    make_dataset(dataset, records)

    with pytest.raises(TextTrainingError, match="absent from the training split"):
        train_text_classifier(dataset, tmp_path / "model.joblib")


def test_rejects_missing_test_split(tmp_path):
    dataset = tmp_path / "no-test.jsonl"
    records = [r for r in sample_records() if r["split"] != "test"]
    make_dataset(dataset, records)

    with pytest.raises(TextTrainingError, match="test.*split is required"):
        train_text_classifier(dataset, tmp_path / "model.joblib")
