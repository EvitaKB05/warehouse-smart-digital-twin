from warehouse_sim.config import load_config
from warehouse_sim.entities import Pallet, StorageZone
from warehouse_sim.routing import build_policy


def make_pallet(storage_class):
    return Pallet(
        id=1,
        storage_class=storage_class,
        category=storage_class,
        fragile=storage_class == "fragile",
        temp_req="chilled" if storage_class == "chilled" else "ambient",
        hazardous=storage_class == "hazardous",
        oversized=storage_class == "oversized",
        priority=2,
        shelf_life_days=30,
        arrival_time=0.0,
        damage_u=0.5,
    )


def make_zones(config, loads=None):
    loads = loads or {}
    zones = {}
    for name, spec in config["storage_zones"].items():
        zone = StorageZone(name=name, capacity=int(spec["capacity"]), kind="storage")
        zone.load = loads.get(name, 0)
        zones[name] = zone
    buffer = StorageZone(
        name="buffer", capacity=int(config["buffer"]["capacity"]), kind="buffer"
    )
    buffer.load = loads.get("buffer", 0)
    zones["buffer"] = buffer
    return zones


def test_baseline_ignores_attributes_and_uses_fixed_order():
    config = load_config()
    zones = make_zones(config)
    policy = build_policy("baseline", config)
    chosen = policy.choose(make_pallet("chilled"), zones)
    assert chosen.name == "ambient"


def test_zonal_uses_primary_zone_then_buffer():
    config = load_config()
    policy = build_policy("zonal", config)
    zones = make_zones(config)
    assert policy.choose(make_pallet("fragile"), zones).name == "fragile"
    zones["fragile"].load = zones["fragile"].capacity
    assert policy.choose(make_pallet("fragile"), zones).name == "buffer"
    zones["buffer"].load = zones["buffer"].capacity
    assert policy.choose(make_pallet("fragile"), zones) is None


def test_adaptive_uses_fallback_zone_before_buffer():
    config = load_config()
    policy = build_policy("adaptive", config)
    zones = make_zones(config)
    assert policy.choose(make_pallet("fragile"), zones).name == "fragile"
    zones["fragile"].load = zones["fragile"].capacity
    assert policy.choose(make_pallet("fragile"), zones).name == "ambient"


def test_adaptive_respects_hard_constraints():
    config = load_config()
    policy = build_policy("adaptive", config)
    zones = make_zones(config)
    zones["hazardous"].load = zones["hazardous"].capacity
    assert policy.choose(make_pallet("hazardous"), zones).name == "buffer"
