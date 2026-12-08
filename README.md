# STRATA AI

**Building the foundations of trustworthy robot learning.**

Strata AI is an independent research and engineering project exploring how to make synthetic training data for robotics more reliable, measurable, and useful for real-world learning.

## The problem

Robotics teams can generate increasingly large amounts of simulated experience. But more data does not automatically mean better data.

A trajectory can be structurally valid while containing physically implausible motion, inconsistent timestamps, incorrect labels, unrealistic contacts, or gaps in scenario coverage. A dataset can look diverse without representing the conditions that matter for deployment.

These weaknesses make it difficult to know which synthetic experiences should be trusted, which should be rejected, and what a dataset actually teaches a robot.

## Our research thesis

**Before synthetic robot data can be scaled with confidence, its quality must be independently measurable.**

Strata is investigating a simulator-agnostic reliability layer that can inspect robot datasets from different simulation and generation systems. Rather than replacing existing simulators, Strata aims to help researchers understand the strengths, weaknesses, and limitations of the data those systems produce.

This is an initial research hypothesis, not a claim that the problem is solved. We will revise it as experiments and evidence accumulate.

## What Strata is exploring

- **Dataset integrity:** Validate schemas, metadata, timestamps, sequence alignment, and provenance.
- **Physical consistency:** Check applicable kinematic constraints, joint limits, state discontinuities, and contact-related signals.
- **Label reliability:** Test whether recorded states, actions, object identities, and annotations agree with the available source information.
- **Scenario coverage:** Measure which objects, environments, task variations, and operating conditions are represented—and which are missing.
- **Reproducibility:** Record dataset versions, generation settings, validation rules, and experiment results.
- **Evidence-based reporting:** Produce transparent quality reports that distinguish passed checks, warnings, failed checks, and checks that cannot be performed with the available data.

Not every dataset exposes the same signals. Strata will report what it can verify and explicitly mark what it cannot.

## First prototype: trajectory dataset validator

The repository now contains an initial Python prototype that accepts a documented CSV trajectory format and checks:

1. Required columns and unique column names.
2. Non-empty trajectory identifiers.
3. Finite, non-negative timestamps.
4. Strictly increasing timestamps within each trajectory.
5. Finite numeric measurement values.
6. Rows with extra values and empty datasets.

It produces a structured JSON report and returns a non-zero exit code when validation fails.

**Important boundary:** this first version does not yet enforce robot-specific joint limits, velocity or acceleration limits, collision/contact validity, coordinate-frame conventions, or physical executability. A successful report is not proof of physical realism or sim-to-real transfer. See [the dataset format specification](docs/dataset-format.md).

## Quick start

Python 3.11 or newer is required.

Create and activate a virtual environment, then install the project with its development tools:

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

Install and run the tests:

```bash
python -m pip install -e ".[dev]"
pytest
```

Validate a dataset and save its report:

```bash
strata validate path/to/trajectory.csv --report build/validation.json
```

## Example input

```csv
trajectory_id,timestamp_s,joint_position_1,joint_position_2
pick-001,0.00,0.12,-0.20
pick-001,0.05,0.14,-0.18
pick-001,0.10,0.17,-0.15
place-001,0.00,-0.10,0.25
```

The full format and current validation boundaries are documented in [docs/dataset-format.md](docs/dataset-format.md).

## How we will measure progress

The next research milestone is a controlled benchmark containing valid reference trajectories and deliberately introduced defects. We will measure:

- Detection precision and recall on known injected defects.
- False-positive rates on valid reference trajectories.
- Coverage metrics with clearly defined scenario dimensions.
- Runtime and memory use as dataset size increases.
- Reproducibility of results across repeated runs.

All benchmark results will include the dataset, checks, assumptions, and limitations needed to interpret them.

## Research principles

1. **Evidence over claims.** Publish measured results, including failures and limitations.
2. **Interoperability over lock-in.** Prefer documented interfaces and portable data formats.
3. **Physics matters.** Treat physical consistency as a measurable requirement, not a visual impression.
4. **Reproducibility matters.** Make validation rules and benchmark procedures inspectable.
5. **Build narrowly, learn quickly.** Prove one valuable capability before expanding the scope.

## Long-term direction

If the research succeeds, Strata could grow into a reliability and evaluation infrastructure layer for synthetic and real robot-learning datasets—helping robotics teams decide what data to trust, where their datasets are weak, and what they should collect or generate next.

## Project status

**Stage:** Early prototype (v0.1).

The initial code and automated tests have been committed. Test execution and benchmark results are still to be verified; capabilities and performance claims will only be added after implementation and testing.

---

**Strata AI**  
*Building the foundations of trustworthy robot learning.*
