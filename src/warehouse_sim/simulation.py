import random
import simpy

from .entities import SimulationResult, StorageZone
from .generator import PalletGenerator
from .metrics import MetricsCollector
from .routing import build_policy


class WarehouseSimulation:
    def __init__(self, config, policy_name, seed, keep_events=False):
        self.config = config
        self.policy_name = policy_name
        self.seed = seed
        self.rng_arrivals = random.Random(seed * 10 + 1)
        self.rng_pallets = random.Random(seed * 10 + 2)
        self.rng_service = random.Random(seed * 10 + 3)
        self.env = simpy.Environment()

        self.zones = {
            name: StorageZone(name=name, capacity=int(spec["capacity"]), kind="storage")
            for name, spec in config["storage_zones"].items()
        }
        self.zones["buffer"] = StorageZone(
            name="buffer", capacity=int(config["buffer"]["capacity"]), kind="buffer"
        )

        sim_cfg = config["simulation"]
        self.duration_sec = float(sim_cfg["duration_hours"]) * 3600.0
        self.warmup_sec = float(sim_cfg["warmup_hours"]) * 3600.0
        self.retry_sec = float(sim_cfg["retry_interval_sec"])

        functional = config["functional"]
        self.receiving_docks_count = int(functional["receiving"]["docks"])
        self.staging_capacity = int(functional["receiving"]["staging_capacity"])
        self.picking_capacity = int(functional["picking"]["capacity"])
        self.shipping_docks_count = int(functional["shipping"]["docks"])

        service = config["service"]
        self.forklift_count = int(service["forklifts"])
        self.unload_mean_sec = float(service["unload_time_min"]) * 60.0
        self.pack_mean_sec = float(service["pack_time_min"]) * 60.0
        self.ship_load_mean_sec = float(service["ship_load_time_min"]) * 60.0
        move = service["move_time_min"]
        self.move_time_params = (
            float(move["min"]) * 60.0,
            float(move["max"]) * 60.0,
            float(move["mode"]) * 60.0,
        )
        dwell = config["storage"]["dwell_time_min"]
        self.dwell_params = (
            float(dwell["min"]) * 60.0,
            float(dwell["max"]) * 60.0,
            float(dwell["mode"]) * 60.0,
        )

        arrivals = config["arrivals"]
        self.arrival_rate_per_sec = float(arrivals["rate_per_hour"]) / 3600.0

        self.policy = build_policy(policy_name, config)
        self.generator = PalletGenerator(config, self.rng_pallets)
        self.collector = MetricsCollector(config)

        self.docks = simpy.Resource(self.env, capacity=self.receiving_docks_count)
        self.forklifts = simpy.Resource(self.env, capacity=self.forklift_count)
        self.shipping_docks = simpy.Resource(
            self.env, capacity=self.shipping_docks_count
        )
        self.staging = simpy.Container(
            self.env, capacity=self.staging_capacity, init=0
        )
        self.packing = simpy.Container(
            self.env, capacity=self.picking_capacity, init=0
        )

        self._truck_seq = 0
        self._pallet_seq = 0
        self.events = [] if keep_events else None

    def _log(self, kind, **payload):
        if self.events is not None:
            self.events.append(
                {"time_sec": round(self.env.now, 3), "kind": kind, **payload}
            )

    def _arrivals(self):
        while True:
            yield self.env.timeout(
                self.rng_arrivals.expovariate(self.arrival_rate_per_sec)
            )
            if self.env.now >= self.duration_sec:
                return
            self._truck_seq += 1
            pallets = self.generator.generate_truck_pallets(
                self._truck_seq, self.env.now, self._pallet_seq + 1
            )
            self._pallet_seq += len(pallets)
            self.collector.record_truck()
            self._log(
                "truck_arrival",
                truck_id=self._truck_seq,
                pallets=len(pallets),
            )
            self.env.process(self._unload_truck(self._truck_seq, pallets))

    def _unload_truck(self, truck_id, pallets):
        with self.docks.request() as dock_request:
            yield dock_request
            self._log("dock_start", truck_id=truck_id)
            for pallet in pallets:
                yield self.env.timeout(
                    self.rng_service.expovariate(1.0 / self.unload_mean_sec)
                )
                if self.env.now >= self.duration_sec:
                    break
                yield self.staging.put(1)
                self.collector.record_generated()
                self._log(
                    "pallet_unloaded",
                    pallet=pallet.id,
                    storage_class=pallet.storage_class,
                )
                self.env.process(self._dispatch_pallet(pallet))
            self._log("dock_end", truck_id=truck_id)

    def _dispatch_pallet(self, pallet):
        with self.forklifts.request() as forklift_request:
            yield forklift_request
            while True:
                dest = self.policy.choose(pallet, self.zones)
                if dest is not None:
                    dest.load += 1
                    if dest.kind == "buffer":
                        self.collector.record_buffer_load(dest.load)
                    break
                yield self.env.timeout(self.retry_sec)
            yield self.staging.get(1)
            start = self.env.now
            move_time = self.rng_service.triangular(*self.move_time_params)
            yield self.env.timeout(move_time)
            self.collector.add_forklift_interval(start, self.env.now)

        self._finalize_placement(pallet, dest)

    def _finalize_placement(self, pallet, dest):
        pallet.place_time = self.env.now
        pallet.zone = dest.name
        damaged = False
        if dest.kind == "storage":
            risk = float(self.config["damage_risk"][pallet.storage_class][dest.name])
            damaged = pallet.damage_u < risk
        pallet.damaged = damaged
        self.collector.record_placement(pallet, dest, damaged)
        self._log(
            "placement",
            pallet=pallet.id,
            storage_class=pallet.storage_class,
            zone=dest.name,
            damaged=damaged,
            t_cycle_min=round((pallet.place_time - pallet.arrival_time) / 60.0, 2),
        )
        self.env.process(self._ship_pallet(pallet, dest))

    def _ship_pallet(self, pallet, zone):
        yield self.env.timeout(self.rng_service.triangular(*self.dwell_params))

        with self.forklifts.request() as forklift_request:
            yield forklift_request
            start = self.env.now
            move_time = self.rng_service.triangular(*self.move_time_params)
            yield self.env.timeout(move_time)
            self.collector.add_forklift_interval(start, self.env.now)

        zone.load -= 1
        if zone.load < 0:
            raise RuntimeError("Zone load became negative")

        yield self.packing.put(1)
        yield self.env.timeout(self.rng_service.expovariate(1.0 / self.pack_mean_sec))
        yield self.packing.get(1)

        with self.shipping_docks.request() as ship_request:
            yield ship_request
            yield self.env.timeout(
                self.rng_service.expovariate(1.0 / self.ship_load_mean_sec)
            )

        self.collector.record_shipment(pallet, self.env.now)
        self._log(
            "shipment",
            pallet=pallet.id,
            storage_class=pallet.storage_class,
            zone=zone.name,
        )

    def run(self):
        self.env.process(self._arrivals())
        self.env.run(until=self.duration_sec)
        metrics = self.collector.summarize(self.duration_sec, self.warmup_sec)
        metrics.update(
            {
                "policy": self.policy.name,
                "seed": self.seed,
                "forklifts": self.forklift_count,
                "rate_per_hour": float(self.config["arrivals"]["rate_per_hour"]),
                "p_fragile": float(self.config["arrivals"]["p_fragile"]),
            }
        )
        events = list(self.events) if self.events is not None else []
        return SimulationResult(metrics=metrics, events=events)


def simulate(config, policy_name="adaptive", seed=0, keep_events=False):
    simulation = WarehouseSimulation(
        config=config, policy_name=policy_name, seed=seed, keep_events=keep_events
    )
    return simulation.run()
