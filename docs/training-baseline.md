# Experimental text-model training baseline

## Purpose

This experiment connects Strata's validated text JSONL data to a small, reproducible model-training workflow. It uses scikit-learn's TF-IDF vectorizer and Logistic Regression classifier.

It is intended to prove the data-to-model integration path with modest CPU requirements. It is not intended to represent modern large language model training.

## Data split policy

The JSONL file must pass Strata's text-dataset validation.

- `train`: the only split used by the pipeline's `fit` method.
- `validation`: held aside for future model selection; it is not used in this baseline run.
- `test`: used once for the evaluation report.

The TF-IDF vocabulary and inverse-document-frequency weights are learned within a scikit-learn Pipeline that is fitted only on the training texts. The test set is never passed to `fit`. This helps prevent preprocessing leakage.

The training split must contain at least two distinct labels. Every test label must also appear in the training split. At least one training record and one test record are required.

## Install

The project declares scikit-learn as a runtime dependency. Install the development extras as usual:

```bash
python -m pip install -e ".[dev]"
```

## Run

```bash
strata train-text examples/text_training_demo.jsonl \
  --model-out build/text-classifier.joblib \
  --report build/training-report.json
```

The command creates:

- `build/text-classifier.joblib`: serialized scikit-learn Pipeline.
- `build/training-report.json`: dataset validation findings, training data counts, and evaluation results.

The report includes test accuracy, macro-F1, per-class precision/recall/F1/support, and a confusion matrix.

## Interpretation

The bundled dataset is intentionally tiny and hand-authored. Its purpose is to make the workflow executable and testable, not to estimate the performance of a classifier on real-world language data.

Do not use its scores as a benchmark, publish them as evidence of model superiority, or generalize them to other tasks. A credible experiment needs a representative dataset, an appropriate evaluation design, a comparison baseline, and enough examples to support the conclusions.

The current baseline does not generate data, fine-tune a foundation model, evaluate semantic quality, or provide a production prediction service.
