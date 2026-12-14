import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from warehouse_sim.config import load_config
from warehouse_sim.simulation import simulate

OUT_DIR = Path(__file__).resolve().parent / "frontend" / "public" / "traces"
OVERRIDES = {
    "simulation": {"duration_hours": 4.0, "warmup_hours": 0.5},
    "arrivals": {"rate_per_hour": 5.0, "p_fragile": 0.30},
    "service": {"forklifts": 4},
}
SEED = 1000
POLICIES = ("baseline", "zonal", "adaptive")


def build_docks(events):
    free = [0, 1, 2]
    truck_dock = {}
    for event in events:
        if event["kind"] == "dock_start":
            dock = free.pop(0)
            truck_dock[event["truck_id"]] = dock
            event["dock"] = dock
        elif event["kind"] == "dock_end":
            dock = truck_dock.get(event["truck_id"])
            if dock is not None:
                free.append(dock)
                free.sort()


def build_moves(events, forklifts=4):
    unload_time = {}
    placement = {}
    for event in events:
        if event["kind"] == "pallet_unloaded":
            unload_time[event["pallet"]] = event["time_sec"]
        elif event["kind"] == "placement":
            placement[event["pallet"]] = event

    last_free = [0.0] * forklifts
    moves = []
    pending = []
    for event in events:
        if event["kind"] == "placement":
            pending.append(("place", event))
        elif event["kind"] == "shipment":
            pending.append(("pick", event))
    pending.sort(key=lambda item: item[1]["time_sec"])

    for kind, event in pending:
        end = float(event["time_sec"])
        pallet = event["pallet"]
        if kind == "place":
            start_target = float(unload_time.get(pallet, max(0.0, end - 25.0)))
            room = max(0.0, end - start_target)
            duration = min(25.0, max(5.0, room * 0.55))
            start = max(start_target, end - duration)
            origin = "staging"
            destination = event["zone"]
            storage_class = event["storage_class"]
        else:
            stored = placement.get(pallet)
            start_target = float(stored["time_sec"]) if stored else max(0.0, end - 30.0)
            start = max(start_target, end - 30.0)
            end = max(start + 4.0, end)
            origin = event["zone"]
            destination = "shipping"
            storage_class = event["storage_class"]

        candidates = [idx for idx in range(forklifts) if last_free[idx] <= start + 1e-6]
        if candidates:
            index = min(candidates, key=lambda idx: last_free[idx])
        else:
            index = min(range(forklifts), key=lambda idx: last_free[idx])
            start = max(start, last_free[index])
            if start >= end:
                end = start + 4.0
        last_free[index] = end
        moves.append(
            {
                "start": round(start, 3),
                "end": round(end, 3),
                "forklift": index,
                "from": origin,
                "to": destination,
                "pallet": pallet,
                "storage_class": storage_class,
                "kind": kind,
            }
        )
    moves.sort(key=lambda item: item["start"])
    return moves


def export_policy(policy):
    config = load_config(OVERRIDES)
    result = simulate(config, policy, seed=SEED, keep_events=True)
    events = sorted(result.events, key=lambda item: (item["time_sec"], item["kind"]))
    build_docks(events)
    moves = build_moves(events, forklifts=int(config["service"]["forklifts"]))
    trace = {
        "meta": {
            "policy": policy,
            "seed": SEED,
            "duration_sec": float(config["simulation"]["duration_hours"]) * 3600.0,
            "warmup_sec": float(config["simulation"]["warmup_hours"]) * 3600.0,
            "forklifts": int(config["service"]["forklifts"]),
            "rate_per_hour": float(config["arrivals"]["rate_per_hour"]),
            "p_fragile": float(config["arrivals"]["p_fragile"]),
            "storage_zones": {
                name: int(spec["capacity"])
                for name, spec in config["storage_zones"].items()
            },
            "buffer_capacity": int(config["buffer"]["capacity"]),
            "metrics": result.metrics,
        },
        "events": events,
        "moves": moves,
    }
    out = OUT_DIR / f"trace_{policy}.json"
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(trace, fh, ensure_ascii=False)
    print(out, len(events), len(moves), result.metrics["damage_rate"])


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for policy in POLICIES:
        export_policy(policy)


if __name__ == "__main__":
    main()
