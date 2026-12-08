import json
from pathlib import Path
import yaml
from datasets import load_dataset


def main() -> None:
    with open("dataset_config.yaml", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)

    output_path = Path(cfg["output_jsonl"])
    output_path.parent.mkdir(parents=True, exist_ok=True)

    label_map = cfg.get("label_map", {})
    max_samples = cfg.get("max_samples_per_split", 200)
    seed = cfg.get("shuffle_seed", 42)
    total_written = 0

    with open(output_path, "w", encoding="utf-8") as out_f:
        for split in cfg.get("splits", ["train"]):
            stream = load_dataset(
                cfg["dataset_name"],
                split=split,
                streaming=True,
            ).shuffle(seed=seed, buffer_size=10_000)

            for idx, row in enumerate(stream):
                if idx >= max_samples:
                    break

                raw_label = row["label"]
                label_str = str(label_map.get(raw_label, raw_label))

                record = {
                    "sample_id": f"{split}-{idx}",
                    "text": row["text"],
                    "label": label_str,
                    "split": split,
                }
                out_f.write(json.dumps(record, ensure_ascii=False) + "\n")
                total_written += 1

    print(f"Wrote {total_written} samples to {output_path}")


if __name__ == "__main__":
    main()
