from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[2]

def load_config():
    with open(ROOT / "configs" / "config.yaml", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    for key, value in cfg["paths"].items():
        cfg["paths"][key] = ROOT / value
    return cfg
