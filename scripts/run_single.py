import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from warehouse_sim.config import load_config
from warehouse_sim.experiments import flatten_metrics
from warehouse_sim.simulation import simulate


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--policy", default="adaptive")
    parser.add_argument("--seed", type=int, default=1000)
    args = parser.parse_args()

    result = simulate(load_config(), args.policy, seed=args.seed, keep_events=True)
    placements = [event for event in result.events if event["kind"] == "placement"]
    shipments = [event for event in result.events if event["kind"] == "shipment"]
    sample_events = placements[:10] + shipments[:5]
    payload = {
        "metrics": flatten_metrics(result.metrics),
        "event_sample": sample_events,
    }
    out_dir = ROOT / "data" / "results"
    out_dir.mkdir(parents=True, exist_ok=True)
    output_path = out_dir / f"single_run_{args.policy}.json"
    with open(output_path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=2)
    print(json.dumps(payload["metrics"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
