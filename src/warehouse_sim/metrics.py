import math
from statistics import mean, stdev


T_CRITICAL_95 = {
    2: 12.706,
    3: 4.303,
    4: 3.182,
    5: 2.776,
    6: 2.571,
    7: 2.447,
    8: 2.365,
    9: 2.306,
    10: 2.262,
    15: 2.145,
    20: 2.093,
    25: 2.064,
    30: 2.045,
}


class MetricsCollector:
    def __init__(self, config):
        self.config = config
        self.classes = list(config["storage_zones"].keys())
        self.generated = 0
        self.placed = 0
        self.trucks_arrived = 0
        self.placements = []
        self.shipments = []
        self.forklift_intervals = []
        self.max_buffer_load = 0

    def record_generated(self):
        self.generated += 1

    def record_truck(self):
        self.trucks_arrived += 1

    def add_forklift_interval(self, start, end):
        if end > start:
            self.forklift_intervals.append((start, end))

    def record_buffer_load(self, load):
        if load > self.max_buffer_load:
            self.max_buffer_load = load

    def record_placement(self, pallet, zone, damaged):
        self.placed += 1
        record = {
            "id": pallet.id,
            "time": pallet.place_time,
            "arrival_time": pallet.arrival_time,
            "storage_class": pallet.storage_class,
            "zone": zone.name,
            "damaged": bool(damaged),
            "t_cycle_sec": pallet.place_time - pallet.arrival_time,
            "t_cycle_min": (pallet.place_time - pallet.arrival_time) / 60.0,
        }
        self.placements.append(record)

    def record_shipment(self, pallet, time):
        self.shipments.append(
            {
                "id": pallet.id,
                "time": time,
                "arrival_time": pallet.arrival_time,
                "storage_class": pallet.storage_class,
                "zone": pallet.zone,
            }
        )

    @staticmethod
    def _t_critical(n):
        if n in T_CRITICAL_95:
            return T_CRITICAL_95[n]
        if n > 30:
            return 1.96
        lower = max(k for k in T_CRITICAL_95 if k <= n)
        return T_CRITICAL_95[lower]

    def summarize(self, duration_sec, warmup_sec):
        window_sec = max(0.0, duration_sec - warmup_sec)
        window_hours = window_sec / 3600.0 if window_sec else 0.0
        records = [
            item
            for item in self.placements
            if warmup_sec <= item["time"] <= duration_sec
        ]
        placed_count = len(records)
        storage_records = [item for item in records if item["zone"] != "buffer"]
        buffer_count = placed_count - len(storage_records)
        damaged_count = sum(1 for item in records if item["damaged"])
        damaged_storage = sum(1 for item in storage_records if item["damaged"])
        t_cycles = [item["t_cycle_min"] for item in records]
        sorted_cycles = sorted(t_cycles)

        total_busy = 0.0
        for start, end in self.forklift_intervals:
            overlap = max(0.0, min(end, duration_sec) - max(start, warmup_sec))
            total_busy += overlap
        forklifts = int(self.config["service"]["forklifts"])
        k_load = (
            total_busy / (forklifts * window_sec)
            if forklifts > 0 and window_sec > 0
            else 0.0
        )

        shipments = [
            item
            for item in self.shipments
            if warmup_sec <= item["time"] <= duration_sec
        ]

        class_damage_rate = {}
        class_placed = {}
        for storage_class in self.classes:
            subset = [item for item in records if item["storage_class"] == storage_class]
            class_placed[storage_class] = len(subset)
            class_damage_rate[storage_class] = (
                sum(1 for item in subset if item["damaged"]) / len(subset)
                if subset
                else 0.0
            )

        p95 = 0.0
        if sorted_cycles:
            index = min(len(sorted_cycles) - 1, int(math.ceil(0.95 * len(sorted_cycles))) - 1)
            p95 = sorted_cycles[index]

        pending_total = self.generated - self.placed
        return {
            "placed": placed_count,
            "placed_total": self.placed,
            "generated": self.generated,
            "pending": pending_total,
            "trucks": self.trucks_arrived,
            "buffer_count": buffer_count,
            "buffer_share": buffer_count / placed_count if placed_count else 0.0,
            "max_buffer_load": self.max_buffer_load,
            "throughput": placed_count / window_hours if window_hours else 0.0,
            "throughput_shipped": len(shipments) / window_hours if window_hours else 0.0,
            "t_cycle_mean_min": mean(t_cycles) if t_cycles else 0.0,
            "t_cycle_p95_min": p95,
            "damage_count": damaged_count,
            "damage_rate": damaged_count / placed_count if placed_count else 0.0,
            "damage_rate_storage": damaged_storage / len(storage_records)
            if storage_records
            else 0.0,
            "k_load": k_load,
            "class_damage_rate": class_damage_rate,
            "class_placed": class_placed,
            "flow_balanced": pending_total >= 0
            and self.placed + pending_total == self.generated,
        }


AGGREGATE_KEYS = [
    "placed",
    "placed_total",
    "generated",
    "pending",
    "trucks",
    "buffer_count",
    "buffer_share",
    "max_buffer_load",
    "throughput",
    "throughput_shipped",
    "t_cycle_mean_min",
    "t_cycle_p95_min",
    "damage_count",
    "damage_rate",
    "damage_rate_storage",
    "k_load",
]


def mean_ci(values):
    values = [float(value) for value in values]
    n = len(values)
    if n == 0:
        return {"mean": 0.0, "std": 0.0, "ci95": 0.0, "cv": 0.0}
    avg = mean(values)
    if n == 1:
        return {"mean": avg, "std": 0.0, "ci95": 0.0, "cv": 0.0}
    sd = stdev(values)
    critical = MetricsCollector._t_critical(n)
    half = critical * sd / math.sqrt(n)
    cv = sd / avg if avg else 0.0
    return {"mean": avg, "std": sd, "ci95": half, "cv": cv}


def aggregate_runs(runs, classes=None):
    classes = classes or []
    aggregated = {}
    for key in AGGREGATE_KEYS:
        aggregated[key] = mean_ci([run[key] for run in runs])
    aggregated["flow_balanced"] = all(bool(run.get("flow_balanced")) for run in runs)
    for storage_class in classes:
        values = [run["class_damage_rate"].get(storage_class, 0.0) for run in runs]
        aggregated[f"class_damage_rate_{storage_class}"] = mean_ci(values)
    return aggregated
