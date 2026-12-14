import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from warehouse_sim.config import load_config, load_experiments
from warehouse_sim.experiments import aggregate_to_flat, flatten_metrics, run_batch


def main():
    experiments = load_experiments()["task1"]
    runs = int(experiments["runs"])
    seed_start = int(experiments["seed_start"])
    base_config = load_config()
    classes = list(base_config["storage_zones"].keys())

    run_rows = []
    summary_rows = []
    for scenario_name, scenario_overrides in experiments["scenarios"].items():
        for policy in ("baseline", "zonal", "adaptive"):
            batch = run_batch(
                base_config,
                runs=runs,
                seed_start=seed_start,
                policy=policy,
                overrides=scenario_overrides,
            )
            for index, metrics in enumerate(batch):
                row = {
                    "scenario": scenario_name,
                    "policy": policy,
                    "run": index + 1,
                    "seed": seed_start + index,
                }
                row.update(flatten_metrics(metrics))
                run_rows.append(row)

            summary = {
                "scenario": scenario_name,
                "policy": policy,
                "runs": runs,
            }
            summary.update(aggregate_to_flat(batch, classes))
            summary_rows.append(summary)
            print(
                f"{scenario_name:8s} {policy:8s} "
                f"T={summary['t_cycle_mean_min_mean']:.2f} "
                f"D={summary['damage_rate_mean'] * 100:.2f}% "
                f"K={summary['k_load_mean']:.3f} "
                f"Q={summary['throughput_mean']:.1f}",
                flush=True,
            )

    out_dir = ROOT / "data" / "results"
    out_dir.mkdir(parents=True, exist_ok=True)
    runs_path = out_dir / "task1_runs.csv"
    summary_path = out_dir / "task1_summary.csv"
    with open(runs_path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(run_rows[0].keys()))
        writer.writeheader()
        writer.writerows(run_rows)
    with open(summary_path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(summary_rows[0].keys()))
        writer.writeheader()
        writer.writerows(summary_rows)
    print(json.dumps({"runs_file": str(runs_path), "summary_file": str(summary_path)}))


if __name__ == "__main__":
    main()
