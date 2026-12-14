import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from warehouse_sim.config import load_config, load_experiments
from warehouse_sim.experiments import aggregate_to_flat, flatten_metrics, run_batch


def main():
    experiments = load_experiments()
    params = experiments["task2"]
    norms = experiments["norms"]
    runs = int(params["runs"])
    seed_start = int(params["seed_start"])
    policy = params["policy"]
    base_config = load_config()
    classes = list(base_config["storage_zones"].keys())

    grid_rows = []
    summary_rows = []
    for rate in params["rates"]:
        for forklifts in params["forklifts"]:
            for p_fragile in params["fragile_share"]:
                overrides = {
                    "arrivals": {"rate_per_hour": float(rate), "p_fragile": float(p_fragile)},
                    "service": {"forklifts": int(forklifts)},
                }
                batch = run_batch(
                    base_config,
                    runs=runs,
                    seed_start=seed_start,
                    policy=policy,
                    overrides=overrides,
                )
                for index, metrics in enumerate(batch):
                    row = {
                        "rate_per_hour": float(rate),
                        "forklifts": int(forklifts),
                        "p_fragile": float(p_fragile),
                        "policy": policy,
                        "run": index + 1,
                        "seed": seed_start + index,
                    }
                    row.update(flatten_metrics(metrics))
                    grid_rows.append(row)

                summary = {
                    "rate_per_hour": float(rate),
                    "forklifts": int(forklifts),
                    "p_fragile": float(p_fragile),
                    "policy": policy,
                    "runs": runs,
                }
                summary.update(aggregate_to_flat(batch, classes))
                summary["t_cycle_ok"] = (
                    summary["t_cycle_mean_min_mean"] <= float(norms["t_cycle_max_min"])
                )
                summary["damage_ok"] = (
                    summary["damage_rate_mean"] <= float(norms["damage_rate_max"])
                )
                summary["k_load_ok"] = (
                    float(norms["k_load_min"])
                    <= summary["k_load_mean"]
                    <= float(norms["k_load_max"])
                )
                summary["throughput_ok"] = (
                    summary["throughput_mean"] >= float(norms["throughput_min"])
                )
                summary["within_norm"] = (
                    summary["t_cycle_ok"]
                    and summary["damage_ok"]
                    and summary["k_load_ok"]
                    and summary["throughput_ok"]
                )
                summary_rows.append(summary)
                print(
                    f"lambda={rate} N={forklifts} p={p_fragile:.2f} "
                    f"T={summary['t_cycle_mean_min_mean']:.1f} "
                    f"D={summary['damage_rate_mean'] * 100:.2f}% "
                    f"K={summary['k_load_mean']:.2f} "
                    f"norm={summary['within_norm']}",
                    flush=True,
                )

    out_dir = ROOT / "data" / "results"
    out_dir.mkdir(parents=True, exist_ok=True)
    runs_path = out_dir / "task2_runs.csv"
    grid_path = out_dir / "task2_grid.csv"
    with open(runs_path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(grid_rows[0].keys()))
        writer.writeheader()
        writer.writerows(grid_rows)
    with open(grid_path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(summary_rows[0].keys()))
        writer.writeheader()
        writer.writerows(summary_rows)
    print(json.dumps({"runs_file": str(runs_path), "grid_file": str(grid_path)}))


if __name__ == "__main__":
    main()
