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

The first Python component validates a documented CSV trajectory format. It checks:

- Required columns and duplicate column names.
- Non-empty trajectory identifiers.
- Finite, non-negative timestamps.
- Strictly increasing timestamps within each trajectory.
- Finite numeric measurement values.
- Rows with extra values and empty datasets.

See [the trajectory dataset format](docs/dataset-format.md) and [the sample dataset](examples/sample_trajectory.csv).

### 2. Labelled text JSONL validator

The second component tests whether Strata's data-quality approach can extend beyond robotics. It accepts JSON Lines (JSONL) text-classification samples with `sample_id`, `text`, `label`, and `split`.

It checks:

- Valid JSON objects and required non-empty string fields.
- Unique sample identifiers.
- Duplicate normalized text within the same split (warning).
- Conflicting labels for the same normalized text (error).
- Exact normalized text overlap between train, validation, and test splits (error).
- Label and split distributions, plus expected labels that are missing (warning).

Text normalization uses Unicode NFKC normalization, case folding, and whitespace collapsing. The cross-split check detects normalized exact-text overlap only; it does not detect semantic paraphrases or prove that all leakage is absent. It also does not determine whether a label is correct.

See [the text dataset format](docs/text-dataset-format.md), [a valid example](examples/text_classification.jsonl), and [a deliberately corrupted example](examples/corrupted_text_classification.jsonl).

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

Install the project with its development tools and run the automated tests:

```bash
python -m pip install -e ".[dev]"
pytest
```

Validate a robot trajectory CSV:

```bash
strata validate examples/sample_trajectory.csv --report build/robot-report.json
```

Validate a text classification JSONL dataset:

```bash
strata validate-text examples/text_classification.jsonl \
  --expected-label positive \
  --expected-label negative \
  --report build/text-report.json
```

Run the intentionally corrupted text example to see the checks report problems:

```bash
strata validate-text examples/corrupted_text_classification.jsonl
```

A validation command prints a JSON report. It exits with code 0 when there are no errors, 1 when validation errors are found, and 2 when the report cannot be written.

## What Strata aims to become

The long-term system is envisioned as modular components for:

- **Data ingestion and preparation:** Work with documented datasets and convert them into consistent, training-ready formats.
- **Data generation and augmentation:** Create or expand examples from explicit task requirements, source data, and domain constraints.
- **Quality and validation:** Detect structural problems, invalid samples, duplicates, coverage gaps, and task-specific quality risks.
- **Training workflow integration:** Connect to existing training and fine-tuning frameworks and track configurations.
- **Model evaluation:** Measure results on suitable held-out data and report limitations.
- **Improvement feedback:** Use observed weaknesses to guide targeted data creation, curation, and subsequent experiments.

Text, images, audio, video, structured data, and physical/robotics data are possible areas of exploration. They will not all be implemented at once.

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

Strata contains a robot trajectory CSV validator and a labelled text JSONL validator, along with example datasets and automated tests. The earlier trajectory-only test suite passed in Codespaces. The expanded text-validation suite now needs to be run in the development environment. Strata does not yet train AI models; the larger data-to-model engine remains a research and engineering ambition.

---

**Strata AI**  
*An engine for better AI training.*
