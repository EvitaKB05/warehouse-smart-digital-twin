import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from warehouse_sim.config import load_experiments
from warehouse_sim.validator import validate_erlang_b


def main():
    params = load_experiments()["validation"]
    result = validate_erlang_b(
        servers=int(params["forklifts"]),
        rate_per_hour=float(params["rate_per_hour"]),
        mean_service_min=float(params["mean_service_min"]),
        total_arrivals=int(params["total_arrivals"]),
        seed=int(params["seed"]),
    )
    out_dir = ROOT / "data" / "results"
    out_dir.mkdir(parents=True, exist_ok=True)
    output_path = out_dir / "validation_erlang.csv"
    with open(output_path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(result.keys()))
        writer.writeheader()
        writer.writerow(result)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
