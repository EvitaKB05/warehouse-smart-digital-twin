from .config import deep_merge
from .metrics import aggregate_runs
from .simulation import simulate


def run_batch(base_config, runs, seed_start, policy, overrides=None):
    config = deep_merge(base_config, overrides) if overrides else base_config
    results = []
    for index in range(runs):
        result = simulate(config, policy, seed=seed_start + index)
        results.append(result.metrics)
    return results


def flatten_metrics(metrics):
    flat = {
        key: value
        for key, value in metrics.items()
        if not isinstance(value, dict)
    }
    for storage_class, rate in metrics.get("class_damage_rate", {}).items():
        flat[f"class_damage_rate_{storage_class}"] = rate
    for storage_class, count in metrics.get("class_placed", {}).items():
        flat[f"class_placed_{storage_class}"] = count
    return flat


def aggregate_to_flat(batch, classes):
    aggregated = aggregate_runs(batch, classes=classes)
    flat = {}
    for key, value in aggregated.items():
        if isinstance(value, dict):
            for stat in ("mean", "std", "ci95", "cv"):
                flat[f"{key}_{stat}"] = value[stat]
        else:
            flat[key] = value
    return flat
