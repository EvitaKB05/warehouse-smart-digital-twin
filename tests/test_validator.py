import math

from warehouse_sim.validator import (
    check_flow_balance,
    erlang_b,
    simulate_loss_system,
    validate_erlang_b,
)


def test_erlang_b_known_values():
    assert math.isclose(erlang_b(1, 1.0), 0.5, rel_tol=1e-9)
    assert math.isclose(erlang_b(2, 2.0), 0.4, rel_tol=1e-9)
    assert erlang_b(3, 0.0) == 0.0


def test_loss_system_simulation_runs():
    result = simulate_loss_system(
        servers=2,
        rate_per_hour=60.0,
        mean_service_min=1.0,
        total_arrivals=500,
        seed=1,
    )
    assert result["arrivals"] == 500
    assert result["accepted"] + result["rejected"] == 500
    assert 0.0 <= result["blocking_probability"] <= 1.0


def test_erlang_validation_passes():
    result = validate_erlang_b(
        servers=4,
        rate_per_hour=120.0,
        mean_service_min=1.6,
        total_arrivals=20000,
        seed=42,
    )
    assert result["passed"] is True


def test_flow_balance_check():
    result = check_flow_balance(
        {"flow_balanced": True, "generated": 10, "placed": 8, "pending": 2}
    )
    assert result["balanced"] is True
    bad = check_flow_balance(
        {"flow_balanced": True, "generated": 10, "placed": 8, "pending": 1}
    )
    assert bad["balanced"] is False
