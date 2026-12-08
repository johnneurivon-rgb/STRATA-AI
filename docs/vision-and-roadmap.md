# Strata AI: product vision and staged roadmap

**Vision:** Make AI model development easier and more effective by connecting data preparation, data creation, quality measurement, training workflows, and model evaluation in a repeatable system.

## Product definition

Strata AI is intended to become a modular data-to-model development engine. It should help a developer move from a task and available data toward a reproducible training experiment, understand the resulting model behaviour, and decide what to improve next.

The ambition is broader than robotics and broader than a synthetic-data generator. Synthetic data may become an important capability, but it is one part of a larger workflow.

## Core product hypothesis

A useful improvement loop may look like this:

1. **Specify:** Define the task, model objective, data constraints, and evaluation criteria.
2. **Prepare:** Ingest, inspect, clean, transform, and version the available data.
3. **Create:** Generate, augment, or annotate examples where a genuine data gap exists.
4. **Validate:** Check structure, quality, coverage, provenance, and task-specific risks.
5. **Train:** Connect the prepared data to an appropriate training or fine-tuning workflow.
6. **Evaluate:** Test the trained model on suitable held-out data and relevant measures.
7. **Improve:** Use observed weaknesses to guide the next data or training iteration.

The loop is a product hypothesis. Each step must be tested independently before Strata presents the complete workflow as a working capability.

## Product boundaries

Strata should avoid trying to rebuild every part of the AI ecosystem immediately.

- Integrate with established model architectures and training frameworks before considering a custom training stack.
- Keep data handling, validation, generation, and evaluation as separable components.
- Make task-specific assumptions explicit. A check that is useful for robot trajectories may be irrelevant to language data.
- Keep training and evaluation datasets properly separated.
- Record provenance, data versions, configuration, and experiment results.
- Report what a tool can and cannot verify.

## Staged roadmap

### Stage 1 — Reliable foundations

Initial trajectory prototype established.

- Document initial dataset contracts.
- Validate structural and basic temporal/numeric integrity.
- Produce machine-readable reports.
- Maintain automated tests and reproducible examples.

**First use case:** robot trajectory CSV validation.

### Stage 2 — Test the approach across domains

Current focus.

- Add a second domain with its own documented data contract.
- Keep domain-specific validation separate while preserving a consistent reporting approach.
- Expose quality and split-distribution summaries.
- Detect simple forms of duplicate data and train/evaluation overlap.
- Test the validators against deliberately corrupted examples and valid reference datasets.

**Second use case:** labelled text-classification JSONL validation.

The text validator is an initial domain-specific component, not yet a universal dataset interface. Semantic duplicate detection and broader leakage analysis remain open problems.

### Stage 3 — Data improvement tools

- Add transformations, deduplication, filtering, and task-aware quality checks.
- Explore controlled data generation and augmentation.
- Track provenance and describe how generated examples were produced.
- Measure quality and coverage rather than treating volume as success.

### Stage 4 — Training workflow integration

- Connect to selected existing training and fine-tuning frameworks.
- Track experiment configuration, data versions, metrics, and resource use.
- Support repeatable comparisons between baseline and Strata-assisted workflows.

### Stage 5 — Evaluation-guided improvement

- Identify model weaknesses using suitable evaluation data.
- Connect those weaknesses to measurable dataset gaps.
- Test whether targeted data improvements produce better model outcomes.
- Repeat experiments and report both gains and regressions.

These stages are a proposed sequence, not commitments to ship every capability.

## What would count as evidence of value?

Strata must demonstrate more than successful execution of a pipeline. Depending on the component, evidence could include:

- Reliable detection of known data defects with low false-positive rates.
- Measurable improvements in coverage or reduction in data-preparation time.
- Reproducible training experiments.
- Better model performance on a held-out evaluation set, compared with a clear baseline.
- Similar benefits across more than one domain or data modality.
- Transparent accounting of compute, time, and data-generation cost.

A synthetic dataset that is larger but does not improve the target model is not, by itself, a success.

## Open research questions

- Which data-quality measurements are useful across modalities, and which must be task-specific?
- How can synthetic data be grounded in real data without merely copying it?
- How should a system detect when generated data is unrealistic, redundant, or misleading?
- How can evaluation failures be translated into useful data-generation targets?
- When does additional data improve generalization, and when does it add noise or cost?
- Which parts of the training workflow should Strata orchestrate, and which should it delegate to existing tools?

We will use experiments and literature review to answer these questions rather than assuming the answers in advance.
