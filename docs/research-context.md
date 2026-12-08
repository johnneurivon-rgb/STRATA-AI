# Research context: the AI data-to-model landscape

**Research snapshot: 8 December 2026**

This document records a few relevant external references that help frame Strata's ambition. It is not a complete competitor analysis.

## 1. Foundation-model platforms are already described as end-to-end systems

The International Telecommunication Union's Recommendation ITU-T F.748.43, approved in March 2025, describes a foundation-model platform across seven areas:

- Data engineering.
- Model pre-training.
- Model optimization.
- Model delivery.
- Model operations.
- Platform capabilities.
- Monitoring.

Its data-engineering scope includes collection, processing, generation, and annotation. Its model-optimization scope includes prompt engineering, fine-tuning, and reinforcement learning.

Reference: [ITU-T F.748.43 — Framework and requirements for the foundation model platform](https://www.itu.int/rec/dologin_pub.asp?id=T-REC-F.748.43-202503-I%21%21PDF-E&lang=f&type=items#page=8)

## 2. Physical-AI data factories already connect several stages

On 16 March 2026, NVIDIA announced its Physical AI Data Factory Blueprint. NVIDIA described it as an architecture for unifying data processing and curation, synthetic data generation, reinforcement learning, and evaluation for physical-AI applications such as robotics, vision AI agents, and autonomous vehicles.

References:
- [NVIDIA Newsroom announcement, 16 March 2026](https://nvidianews.nvidia.com/news/nvidia-announces-open-physical-ai-data-factory-blueprint-to-accelerate-robotics-vision-ai-agents-and-autonomous-vehicle-development/)
- [NVIDIA Cosmos platform](https://www.nvidia.com/en-us/ai/cosmos/)

This demonstrates that an integrated data workflow is an active area of development. It does not mean every workflow or modality is solved.

## 3. General-purpose model data preparation is also advancing

In a November 2026 announcement, AWS described Amazon SageMaker AI data-preparation capabilities including synthetic training, evaluation, and test data generation; data-quality evaluation; and data transformation. The announcement describes grounding generated data in seed datasets and documents, and checking issues such as duplicates, label noise, and answer leakage.

Reference: [AWS — AI data preparation capabilities in Amazon SageMaker](https://aws.amazon.com/blogs/machine-learning/announcing-ai-data-preparation-capabilities-in-amazon-sagemaker-build-high-quality-datasets-for-model-development-workflows/)

## 4. What this means for Strata

The broad idea of combining data generation, preparation, validation, and model development is not unique on its own. Strata should not claim to be the first platform to connect these stages.

A more useful research question is:

**Can Strata provide a modular, reproducible feedback loop that connects data quality and targeted data improvements to measurable model-level outcomes across more than one domain?**

That question is still open. Strata must demonstrate its value against existing workflows and tools.

## 5. Important caveats

- The references above are selected examples, not a complete market map.
- Product announcements describe intended capabilities; they do not independently establish performance for every use case.
- Strata has not yet benchmarked itself against these products.
- The current Strata repository is an early prototype. It does not yet provide the full data-to-model workflow described in the product vision.
