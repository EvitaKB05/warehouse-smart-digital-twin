import math

from warehouse_sim.config import load_config
from warehouse_sim.simulation import simulate
from warehouse_sim.validator import check_flow_balance


SHORT = {
    "simulation": {"duration_hours": 2.0, "warmup_hours": 0.5},
    "arrivals": {"rate_per_hour": 4.0},
    "service": {"forklifts": 5},
}


def test_all_policies_run_without_errors():
    for policy in ("baseline", "zonal", "adaptive"):
        result = simulate(load_config(SHORT), policy, seed=10)
        metrics = result.metrics
        assert metrics["placed"] > 0
        assert metrics["throughput"] > 0
        assert 0.0 <= metrics["damage_rate"] <= 1.0
        assert 0.0 <= metrics["k_load"] <= 1.0
        assert math.isfinite(metrics["t_cycle_mean_min"])
        assert check_flow_balance(metrics)["balanced"] is True


def test_simulation_is_deterministic():
    config = load_config(SHORT)
    first = simulate(config, "adaptive", seed=11).metrics
    second = simulate(config, "adaptive", seed=11).metrics
    for key in ("placed", "throughput", "t_cycle_mean_min", "damage_rate", "k_load"):
        assert first[key] == second[key]


def test_baseline_has_higher_damage_than_zonal():
    config = load_config(SHORT)
    baseline = simulate(config, "baseline", seed=12).metrics
    zonal = simulate(config, "zonal", seed=12).metrics
    assert baseline["damage_rate"] > zonal["damage_rate"]


def test_events_are_collected_when_requested():
    result = simulate(load_config(SHORT), "adaptive", seed=13, keep_events=True)
    assert result.events
    assert any(event["kind"] == "placement" for event in result.events)
