# Strata labelled text dataset format, version 1

The first text-data validator accepts JSON Lines (JSONL): one JSON object per
non-empty line. It is designed for simple text-classification datasets.

## Required fields

| Field | Type | Meaning |
| --- | --- | --- |
| `sample_id` | string | Unique identifier for the sample |
| `text` | string | Input text |
| `label` | string | Classification label |
| `split` | string | One of `train`, `validation`, or `test` |

All four fields must be present, must be strings, and must not be empty.
Additional fields are allowed and ignored by this first validator so that
users can retain source metadata.

## Example

```jsonl
{"sample_id":"review-001","text":"The battery lasts all day.","label":"positive","split":"train"}
{"sample_id":"review-002","text":"The package arrived damaged.","label":"negative","split":"train"}
{"sample_id":"review-003","text":"Setup was simple.","label":"positive","split":"validation"}
{"sample_id":"review-004","text":"The product stopped working.","label":"negative","split":"test"}
```

## Checks performed

- Valid JSON object on each non-empty line.
- Required, non-empty string fields.
- Unique sample identifiers.
- Duplicate text within a split (reported as a warning).
- Same normalized text assigned conflicting labels (reported as an error).
- Exact normalized text appearing in more than one split (reported as an error).
- Expected labels missing from the dataset (reported as a warning).

Text normalization for duplicate comparison uses Unicode NFKC normalization,
case folding, and whitespace collapsing.

Use `--expected-label` more than once to report categories that should be
present. The report also includes label and split counts to make class
distribution visible. Strata does not yet determine whether a distribution is
statistically balanced; that requires task-specific expectations and data.

## Important limitations

The cross-split check detects normalized exact-text overlaps only. It does
not detect semantic paraphrases, near-duplicates, translated copies, or other
forms of possible leakage. It does not decide whether a label is factually
correct, whether the text is safe or representative, or whether a model will
learn from the sample.

A clean report is a limited structural and consistency check, not a guarantee
of dataset quality or model performance.
