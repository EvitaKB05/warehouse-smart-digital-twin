from copy import deepcopy
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[2]
CONFIG_DIR = ROOT / "configs"


def load_yaml(path):
    with open(path, "r", encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def deep_merge(base, override):
    result = deepcopy(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = deep_merge(result[key], value)
        else:
            result[key] = deepcopy(value)
    return result


def load_config(overrides=None, base_path=None, zones_path=None):
    base = load_yaml(base_path or CONFIG_DIR / "base.yaml")
    zones = load_yaml(zones_path or CONFIG_DIR / "zones.yaml")
    config = deep_merge(base, zones)
    if overrides:
        config = deep_merge(config, overrides)
    return config


def load_experiments(path=None):
    return load_yaml(path or CONFIG_DIR / "experiments.yaml")
