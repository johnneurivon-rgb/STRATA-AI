"""Baseline training for Strata's labelled text-classification datasets."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

import joblib
import sklearn
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.pipeline import Pipeline

from strata.text_validator import validate_text_jsonl


class TextTrainingError(ValueError):
    """Raised when a text dataset cannot safely be used for the baseline run."""


def _load_records(path: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8-sig") as stream:
        for raw_line in stream:
            if raw_line.strip():
                record = json.loads(raw_line)
                if isinstance(record, dict):
                    records.append(record)
    return records


def train_text_classifier(
    dataset_path: str | Path,
    model_path: str | Path,
) -> dict[str, Any]:
    """Train a TF-IDF + Logistic Regression baseline.

    Only records assigned to the 'train' split are used by fit().
    The 'validation' split is counted but held aside for future model choices.
    The 'test' split is used once for the evaluation report.
    """

    dataset = Path(dataset_path)
    artifact = Path(model_path)

    validation = validate_text_jsonl(dataset)
    if not validation.is_valid:
        codes = sorted({issue.code for issue in validation.issues if issue.severity == "error"})
        raise TextTrainingError(
            "Dataset validation failed; fix these errors before training: "
            + ", ".join(codes)
        )

    try:
        records = _load_records(dataset)
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise TextTrainingError(f"Could not load the validated dataset: {exc}") from exc

    train_records = [row for row in records if row["split"] == "train"]
    validation_records = [row for row in records if row["split"] == "validation"]
    test_records = [row for row in records if row["split"] == "test"]

    if not train_records:
        raise TextTrainingError("At least one record in the 'train' split is required.")
    if not test_records:
        raise TextTrainingError("At least one record in the 'test' split is required.")

    train_texts = [row["text"].strip() for row in train_records]
    train_labels = [row["label"].strip() for row in train_records]
    test_texts = [row["text"].strip() for row in test_records]
    test_labels = [row["label"].strip() for row in test_records]

    classes = sorted(set(train_labels))
    if len(classes) < 2:
        raise TextTrainingError(
            "The training split must contain at least two distinct labels."
        )

    unseen_test_labels = sorted(set(test_labels) - set(classes))
    if unseen_test_labels:
        raise TextTrainingError(
            "The test split contains labels absent from the training split: "
            + ", ".join(unseen_test_labels)
        )

    pipeline = Pipeline(
        steps=[
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2))),
            (
                "classifier",
                LogisticRegression(max_iter=1000, random_state=42),
            ),
        ]
    )

    try:
        pipeline.fit(train_texts, train_labels)
        predictions = pipeline.predict(test_texts)
    except ValueError as exc:
        raise TextTrainingError(
            "Could not fit the baseline model. Check that training text contains "
            f"usable words and enough examples: {exc}"
        ) from exc

    try:
        artifact.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(pipeline, artifact)
    except (OSError, ValueError) as exc:
        raise TextTrainingError(f"Could not save model artifact: {exc}") from exc

    train_distribution = dict(sorted(Counter(train_labels).items()))
    report: dict[str, Any] = {
        "schema_version": "1.0",
        "status": "completed",
        "dataset": str(dataset),
        "model_artifact": str(artifact),
        "dataset_validation": validation.to_dict(),
        "model": {
            "algorithm": "TF-IDF + Logistic Regression",
            "vectorizer": "TfidfVectorizer(ngram_range=(1, 2))",
            "classifier": "LogisticRegression(max_iter=1000, random_state=42)",
            "scikit_learn_version": sklearn.__version__,
        },
        "data_usage": {
            "training_records_used_for_fit": len(train_records),
            "validation_records_held_out": len(validation_records),
            "test_records_used_for_evaluation": len(test_records),
            "training_label_distribution": train_distribution,
        },
        "evaluation": {
            "split": "test",
            "accuracy": float(accuracy_score(test_labels, predictions)),
            "macro_f1": float(
                f1_score(test_labels, predictions, average="macro", zero_division=0)
            ),
            "per_class": classification_report(
                test_labels,
                predictions,
                labels=classes,
                output_dict=True,
                zero_division=0,
            ),
            "confusion_matrix": {
                "labels": classes,
                "counts": confusion_matrix(
                    test_labels,
                    predictions,
                    labels=classes,
                ).tolist(),
            },
        },
        "limitations": [
            "This is a lightweight baseline, not a foundation model.",
            "A tiny example dataset is only a software smoke test; its metrics are not evidence of generalization.",
            "The validation split is held out and is not used for fitting or final test evaluation.",
            "Model performance depends on dataset size, quality, representativeness, and task difficulty.",
        ],
    }
    return report
