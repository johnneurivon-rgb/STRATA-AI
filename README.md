# STRATA AI

**An engine for better AI training.**

Strata AI is an independent research and engineering project exploring how to make building, training, and improving AI models easier and more effective.

The long-term vision is a modular engine that connects the work surrounding model training: preparing and creating data, checking its quality, running reproducible training workflows, evaluating model behaviour, and using evaluation results to guide the next improvement cycle.

**Strata is not limited to robotics.** It is intended to support AI development across different domains and data types. Robotics is one useful research area, but it is not the boundary of the project.

## The problem

AI development is often split across separate tools and workflows. Teams may need to find or collect data, clean and transform it, generate missing examples, label samples, validate quality, prepare training runs, evaluate models, and repeat the process.

More data does not automatically produce a better model. Poor coverage, noisy labels, duplicates, leakage between training and evaluation sets, weak evaluation, or an unrepeatable training process can undermine the result.

Strata is exploring how to connect these stages so developers can understand what went into a model, what worked, what failed, and what to improve next.

## Our research thesis

**Better model development requires a measurable feedback loop between data, training, and evaluation.**

Our initial hypothesis is that a modular engine can help teams:

1. Prepare and transform data for a chosen model and task.
2. Generate or augment targeted examples where appropriate.
3. Validate data quality, coverage, and provenance.
4. connect prepared datasets to reproducible training workflows.
5. Evaluate model performance and identify meaningful weaknesses.
6. Use those findings to guide the next data and training iteration.

This is a research direction, not a claim that Strata already performs all these functions. We will test each capability and revise the thesis when evidence requires it.

## What Strata aims to become

The long-term system is envisioned as a set of interoperable components:

- **Data ingestion and preparation:** Work with documented datasets and convert them into consistent, training-ready formats.
- **Data generation and augmentation:** Create or expand examples from explicit task requirements, source data, and domain constraints.
- **Quality and validation:** Detect structural problems, invalid samples, duplicates, coverage gaps, and other task-specific quality risks.
- **Training workflow integration:** Connect datasets to existing training and fine-tuning frameworks, track configurations, and make experiments reproducible.
- **Model evaluation:** Measure results against suitable evaluation data and report limitations rather than relying on vague claims.
- **Improvement feedback:** Use observed model weaknesses to guide targeted data creation, curation, and subsequent experiments.

Text, images, audio, video, structured data, and physical/robotics data are possible areas of exploration. They will not all be implemented at once. Each modality requires its own data formats, quality checks, and evaluation methods.

## First working component: trajectory dataset validator

Strata currently has a small Python prototype that validates a documented CSV format for robot trajectories. This is the first proving ground for data-quality checks—not a definition of the entire product.

The validator currently checks:

1. Required columns and duplicate column names.
2. Non-empty trajectory identifiers.
3. Finite, non-negative timestamps.
4. Strictly increasing timestamps within each trajectory.
5. Finite numeric measurement values.
6. Rows with extra values and empty datasets.

It produces a structured JSON report and returns a non-zero exit code when validation fails.

The current Codespaces checkpoint is **10 automated tests passing**. A seven-row, two-trajectory sample dataset passed validation, while a deliberately corrupted dataset produced three expected findings: a repeated timestamp, a non-finite measurement, and a negative timestamp.

**Important boundary:** the current validator does not yet enforce robot-specific joint limits, velocity or acceleration limits, collision/contact validity, coordinate-frame conventions, or physical executability. It does not train AI models. A successful report is not proof of physical realism or model improvement. See [the dataset format specification](docs/dataset-format.md).

## Development approach

We will build the system in stages:

1. Establish reliable dataset contracts, validation reports, and reproducible tests.
2. Separate domain-specific checks from the shared data and experiment infrastructure.
3. Add a second model/data domain to test whether the architecture is genuinely reusable.
4. Explore data generation, augmentation, and quality measurement for that domain.
5. Integrate with existing training frameworks and record comparable experiment results.
6. Investigate a feedback loop that connects evaluation findings to targeted data improvements.

The order may change as research and experiments reveal what is most valuable.

## How we will measure progress

We will distinguish software correctness from model-level value.

For data tooling, we will measure defect detection, false positives, coverage, runtime, memory use, and reproducibility using controlled datasets with documented expected results.

For model-training workflows, we will compare suitable baselines and Strata-assisted workflows using the same model, task, data splits, evaluation procedure, and compute conditions wherever possible. We will report changes in model performance alongside data-generation cost, training time, and other relevant resource use.

We will not claim that Strata makes models more powerful unless controlled experiments support that conclusion.

## Research principles

1. **Evidence over claims.** Publish measured results, including failures and limitations.
2. **Modularity over lock-in.** Prefer reusable components and documented interfaces.
3. **Reproducibility matters.** Record data versions, configurations, checks, and experiment results.
4. **Task-aware quality.** Data quality depends on what a model is being trained to do.
5. **Build narrowly, expand deliberately.** Prove each capability before presenting it as a platform feature.

## Research context

The wider AI ecosystem already includes platforms and frameworks covering multiple stages of data engineering and model development. Our challenge is therefore not simply to collect many features under one name. We need to discover and demonstrate a specific workflow improvement that is useful, measurable, and interoperable.

See [the initial research context and references](docs/research-context.md) and [the product vision and staged roadmap](docs/vision-and-roadmap.md).

## Project status

**Stage:** Early research prototype (v0.1).

The repository contains a working trajectory CSV validator, example datasets, and automated tests. The broader data-to-model engine remains a research and engineering ambition; its future components will be added only as they are designed, implemented, and tested.

---

**Strata AI**  
*An engine for better AI training.*
