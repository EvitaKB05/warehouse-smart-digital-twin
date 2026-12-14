import random
import simpy


def erlang_b(servers, offered_load):
    if servers <= 0:
        return 1.0
    if offered_load <= 0:
        return 0.0
    blocking = 1.0
    for k in range(1, servers + 1):
        blocking = offered_load * blocking / (k + offered_load * blocking)
    return blocking


def simulate_loss_system(
    servers, rate_per_hour, mean_service_min, total_arrivals, seed
):
    rng = random.Random(seed)
    env = simpy.Environment()
    servers_resource = simpy.Resource(env, capacity=servers)
    mean_service_sec = mean_service_min * 60.0
    mean_interarrival_sec = 3600.0 / rate_per_hour
    stats = {"arrivals": 0, "accepted": 0, "rejected": 0}

    def service():
        with servers_resource.request() as request:
            yield request
            yield env.timeout(rng.expovariate(1.0 / mean_service_sec))

    def arrivals():
        for _ in range(total_arrivals):
            yield env.timeout(rng.expovariate(1.0 / mean_interarrival_sec))
            stats["arrivals"] += 1
            if servers_resource.count < servers:
                stats["accepted"] += 1
                env.process(service())
            else:
                stats["rejected"] += 1

    env.process(arrivals())
    env.run()

    simulated = stats["rejected"] / stats["arrivals"] if stats["arrivals"] else 0.0
    return {
        **stats,
        "blocking_probability": simulated,
    }


def validate_erlang_b(
    servers,
    rate_per_hour,
    mean_service_min,
    total_arrivals,
    seed,
    tolerance_pct=5.0,
):
    offered_load = rate_per_hour * (mean_service_min / 60.0)
    analytic = erlang_b(servers, offered_load)
    simulation = simulate_loss_system(
        servers=servers,
        rate_per_hour=rate_per_hour,
        mean_service_min=mean_service_min,
        total_arrivals=total_arrivals,
        seed=seed,
    )
    simulated = simulation["blocking_probability"]
    relative_error_pct = (
        abs(simulated - analytic) / analytic * 100.0 if analytic > 0 else 0.0
    )
    return {
        "servers": servers,
        "offered_load": offered_load,
        "rate_per_hour": rate_per_hour,
        "mean_service_min": mean_service_min,
        "total_arrivals": total_arrivals,
        "accepted": simulation["accepted"],
        "rejected": simulation["rejected"],
        "analytic_blocking": analytic,
        "simulated_blocking": simulated,
        "relative_error_pct": relative_error_pct,
        "tolerance_pct": tolerance_pct,
        "passed": relative_error_pct <= tolerance_pct,
    }


def check_flow_balance(metrics):
    balanced = bool(metrics.get("flow_balanced", False))
    generated = int(metrics.get("generated", 0))
    placed = int(metrics.get("placed_total", metrics.get("placed", 0)))
    pending = int(metrics.get("pending", 0))
    return {
        "balanced": balanced and pending >= 0 and placed + pending == generated,
        "generated": generated,
        "placed": placed,
        "pending": pending,
    }
