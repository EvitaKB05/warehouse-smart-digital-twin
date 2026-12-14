import math

from warehouse_sim.metrics import aggregate_runs, mean_ci


def test_mean_ci_basic():
    result = mean_ci([1.0, 2.0, 3.0, 4.0, 5.0])
    assert math.isclose(result["mean"], 3.0)
    assert result["std"] > 0
    assert result["ci95"] > 0
    assert result["cv"] > 0


def test_mean_ci_empty():
    result = mean_ci([])
    assert result == {"mean": 0.0, "std": 0.0, "ci95": 0.0, "cv": 0.0}


def test_aggregate_runs_counts_class_damage():
    run = {
        "placed": 10,
        "placed_total": 10,
        "generated": 10,
        "pending": 0,
        "trucks": 1,
        "buffer_count": 0,
        "buffer_share": 0.0,
        "max_buffer_load": 0,
        "throughput": 50.0,
        "throughput_shipped": 40.0,
        "t_cycle_mean_min": 12.0,
        "t_cycle_p95_min": 20.0,
        "damage_count": 1,
        "damage_rate": 0.1,
        "damage_rate_storage": 0.1,
        "k_load": 0.8,
        "class_damage_rate": {"fragile": 0.2},
        "flow_balanced": True,
    }
    result = aggregate_runs([run], classes=["fragile"])
    assert math.isclose(result["damage_rate"]["mean"], 0.1)
    assert math.isclose(result["class_damage_rate_fragile"]["mean"], 0.2)
    assert result["flow_balanced"] is True
