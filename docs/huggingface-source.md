# Hugging Face data-source scaffold

## Current repository state

The repository contains:

- `dataset_config.yaml`, configured for `stanfordnlp/imdb` and its `train` split.
- `src/load_data.py`, which calls `load_dataset(..., streaming=True)`.
- `.github/workflows/sync-data.yml`, which installs Hugging Face Datasets and PyYAML and runs the loader on push.

At present, the script creates a streaming dataset object but does not iterate through it, write examples to disk, convert labels, or invoke model training. It is a loading scaffold, not yet a working data-ingestion pipeline.

Hugging Face documents that streaming examples are delivered as the dataset is iterated. See the [official streaming guide](https://huggingface.co/docs/datasets/en/stream).

## Configured dataset

The configured source is [stanfordnlp/imdb](https://huggingface.co/datasets/stanfordnlp/imdb), a binary movie-review sentiment dataset. Its dataset card lists:

- `text`: review text.
- `label`: a two-class label, with 0 = `neg` and 1 = `pos`.
- 25,000 examples in `train`.
- 25,000 examples in `test`.
- 50,000 examples in `unsupervised`.

The official test split must remain reserved for final evaluation. Any validation subset should be created from the training split only.

## Next integration work

A complete adapter should:

1. Load the configured dataset and explicitly select train and test sources.
2. Iterate over streamed examples and enforce a documented sample limit.
3. Convert source fields and label values to Strata's text JSONL schema.
4. Create stable sample identifiers and record source provenance.
5. Create validation data only from the official training split.
6. Run Strata's text validator on the exported dataset.
7. Pass the validated result to the existing `train-text` baseline.
8. Record the dataset name, revision, selected split ranges, sample limits, and random seed in an experiment manifest.

The adapter should not copy the downloaded dataset into Git. Generated local data should be stored in an ignored build or data directory.
