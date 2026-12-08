import yaml
from datasets import load_dataset

with open("dataset_config.yaml") as f:
    cfg = yaml.safe_load(f)

dataset = load_dataset(cfg["dataset_name"], split=cfg["split"], streaming=True)
