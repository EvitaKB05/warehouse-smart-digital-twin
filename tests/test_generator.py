import random

from warehouse_sim.config import load_config
from warehouse_sim.generator import PalletGenerator


def test_pallet_count_is_positive():
    config = load_config()
    generator = PalletGenerator(config, random.Random(1))
    for _ in range(100):
        assert generator.draw_pallet_count() >= 1


def test_generated_pallets_have_valid_attributes():
    config = load_config()
    generator = PalletGenerator(config, random.Random(2))
    pallets = generator.generate_truck_pallets(1, 0.0, 1)
    assert pallets
    valid_classes = set(config["storage_zones"].keys())
    for pallet in pallets:
        assert pallet.storage_class in valid_classes
        assert pallet.category == config["classes"]["categories"][pallet.storage_class]
        assert pallet.fragile == (pallet.storage_class == "fragile")
        assert pallet.temp_req == (
            "chilled" if pallet.storage_class == "chilled" else "ambient"
        )
        assert pallet.hazardous == (pallet.storage_class == "hazardous")
        assert pallet.oversized == (pallet.storage_class == "oversized")
        assert 0.0 <= pallet.damage_u <= 1.0


def test_generator_is_reproducible():
    config = load_config()
    first = PalletGenerator(config, random.Random(10)).generate_truck_pallets(1, 0.0, 1)
    second = PalletGenerator(config, random.Random(10)).generate_truck_pallets(1, 0.0, 1)
    assert [p.storage_class for p in first] == [p.storage_class for p in second]
    assert [p.damage_u for p in first] == [p.damage_u for p in second]


def test_probability_validation():
    config = load_config()
    config["arrivals"]["p_fragile"] = 0.9
    try:
        PalletGenerator(config, random.Random(1))
    except ValueError:
        pass
    else:
        raise AssertionError("Expected ValueError for invalid probabilities")
