# STRATA AI

**An engine for better AI training.**

Strata AI is an independent research and engineering project exploring how to make building, training, and improving AI models easier and more effective.

The long-term vision is a modular engine that connects data preparation and creation, quality validation, reproducible training workflows, model evaluation, and evidence-guided improvement.

**Strata is not limited to robotics.** It is intended to support AI development across different domains and data types. Robotics is one useful research area, and labelled text is our second proof of concept.

## The problem

AI development is often split across separate tools and workflows. Teams may need to collect data, clean and transform it, generate missing examples, annotate samples, validate quality, prepare training runs, evaluate models, and repeat the process.

More data does not automatically produce a better model. Poor coverage, noisy labels, duplicates, leakage between training and evaluation sets, or unrepeatable training can undermine results.

Strata is exploring how to connect these stages so developers can understand what went into a model, what worked, what failed, and what to improve next.

## Our research thesis

**Better model development requires a measurable feedback loop between data, training, and evaluation.**

The long-term system may help developers:

1. Prepare and transform data for a chosen model and task.
2. Generate or augment targeted examples where appropriate.
3. Validate data quality, coverage, and provenance.
4. Connect prepared datasets to reproducible training workflows.
5. Evaluate model performance and identify meaningful weaknesses.
6. Use those findings to guide the next data and training iteration.

This is a research direction, not a claim that Strata already performs all these functions. Each capability must be implemented and tested before being presented as available.

## Current working components

### 1. Robot trajectory CSV validator

The first Python component validates a documented CSV trajectory format. It checks required columns, unique column names, trajectory identifiers, timestamp order, finite numeric measurements, extra values, and empty datasets.

See [the trajectory dataset format](docs/dataset-format.md) and [the sample dataset](examples/sample_trajectory.csv).

### 2. Labelled text JSONL validator

The second component validates text-classification JSONL samples with `sample_id`, `text`, `label`, and `split`. It checks record structure, duplicate IDs, normalized exact-text duplicates, conflicting labels, cross-split exact-text overlap, and label/split distributions.

The cross-split check detects normalized exact-text overlap only; it does not detect semantic paraphrases or prove that all leakage is absent.

See [the text dataset format](docs/text-dataset-format.md), [a valid example](examples/text_classification.jsonl), and [a deliberately corrupted example](examples/corrupted_text_classification.jsonl).

### 3. Experimental text-model training baseline

Strata includes an initial CPU-friendly text-classification training command using scikit-learn:

- TF-IDF text features.
- Logistic Regression classifier.
- Fit on the `train` split only.
- Keep the `validation` split out of fitting and final evaluation.
- Evaluate on the `test` split.
- Save a model artifact and a JSON report with accuracy, macro-F1, per-class metrics, and a confusion matrix.

This is a first integration experiment, not a foundation model or a claim of improved model quality. The tiny included dataset is intended only to verify the workflow; its metrics are not scientifically meaningful.

## Hugging Face data-source experiment

The repository also contains an initial Hugging Face loader scaffold. `dataset_config.yaml` points to `stanfordnlp/imdb`, and `src/load_data.py` creates a streaming dataset object.

Hugging Face streaming is lazy: examples are delivered as the dataset is iterated. The current scaffold does not yet consume records, convert them into Strata's JSONL format, or connect them to model training. The GitHub Actions workflow is therefore a loading scaffold, not an end-to-end training pipeline.

The IMDB dataset card describes 25,000 training reviews and 25,000 test reviews, plus 50,000 unlabelled examples. We will preserve the official test split and create any validation subset only from training data. See [the dataset card](https://huggingface.co/datasets/stanfordnlp/imdb) and [the Hugging Face streaming guide](https://huggingface.co/docs/datasets/en/stream).

## Quick start

Python 3.11 or newer is required.

Create and activate a virtual environment:

```bash
python -m venv .venv
```

On macOS or Linux:

```bash
source .venv/bin/activate
```

On Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install the project and development dependencies and run the automated tests:

```bash
python -m pip install -e ".[dev]"
pytest
```

Validate a robot trajectory CSV:

```bash
strata validate examples/sample_trajectory.csv --report build/robot-report.json
```

Validate a text dataset:

```bash
strata validate-text examples/text_classification.jsonl \
  --expected-label positive \
  --expected-label negative \
  --report build/text-report.json
```

Train and evaluate the text baseline:

```bash
strata train-text examples/text_training_demo.jsonl \
  --model-out build/text-classifier.joblib \
  --report build/training-report.json
```

See [the training baseline notes](docs/training-baseline.md) for the split policy, outputs, and limitations.

## How we will measure progress

For data tooling, we will measure defect detection, false positives, coverage, runtime, memory use, and reproducibility using controlled datasets with documented expected results.

For model-training workflows, we will compare suitable baselines and Strata-assisted workflows using the same model, task, data splits, evaluation procedure, and compute conditions wherever possible. We will report model performance alongside data-generation cost, training time, and other relevant resource use.

We will not claim that Strata makes models more powerful unless controlled experiments support that conclusion.

## Research principles

1. **Evidence over claims.** Publish measured results, including failures and limitations.
2. **Modularity over lock-in.** Prefer reusable components and documented interfaces.
3. **Reproducibility matters.** Record data versions, configurations, checks, and experiment results.
4. **Task-aware quality.** Data quality depends on what a model is being trained to do.
5. **Build narrowly, expand deliberately.** Prove each capability before presenting it as a platform feature.

See [the product vision and staged roadmap](docs/vision-and-roadmap.md) and [the initial research context](docs/research-context.md).

## Project status

**Stage:** Early research prototype (v0.1).

Strata contains a robot trajectory validator, a labelled text dataset validator, and an experimental text-classification training baseline. The Hugging Face source scaffold is not yet integrated with the training command. Performance on the small demonstration dataset is not evidence of generalization or superiority over other systems.

---

**Strata AI**  
*An engine for better AI training.*
