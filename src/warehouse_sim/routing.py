class RoutingPolicy:
    name = "base"

    def choose(self, pallet, zones):
        raise NotImplementedError


class BaselineRouting(RoutingPolicy):
    name = "baseline"

    def __init__(self, config):
        self.order = config["baseline_order"]
        self.buffer_name = "buffer"

    def choose(self, pallet, zones):
        for name in self.order:
            zone = zones.get(name)
            if zone is not None and not zone.is_full:
                return zone
        buffer = zones.get(self.buffer_name)
        if buffer is not None and not buffer.is_full:
            return buffer
        return None


class ZonalRouting(RoutingPolicy):
    name = "zonal"

    def __init__(self, config):
        self.primary = config["classes"]["primary_zone"]
        self.buffer_name = "buffer"

    def choose(self, pallet, zones):
        zone = zones.get(self.primary[pallet.storage_class])
        if zone is not None and not zone.is_full:
            return zone
        buffer = zones.get(self.buffer_name)
        if buffer is not None and not buffer.is_full:
            return buffer
        return None


class AdaptiveRouting(RoutingPolicy):
    name = "adaptive"

    def __init__(self, config):
        self.primary = config["classes"]["primary_zone"]
        self.allowed = config["classes"]["allowed_zones"]
        self.risk = config["damage_risk"]
        self.load_weight = float(config["adaptive_load_weight"])
        self.buffer_name = "buffer"

    def choose(self, pallet, zones):
        storage_class = pallet.storage_class
        candidates = []
        for name in self.allowed[storage_class]:
            zone = zones.get(name)
            if zone is not None and not zone.is_full:
                risk = float(self.risk[storage_class].get(name, 1.0))
                score = risk + self.load_weight * zone.load_ratio
                is_primary = 0 if name == self.primary[storage_class] else 1
                candidates.append((score, is_primary, name, zone))
        if candidates:
            candidates.sort(key=lambda item: (item[0], item[1], item[2]))
            return candidates[0][3]
        buffer = zones.get(self.buffer_name)
        if buffer is not None and not buffer.is_full:
            return buffer
        return None


def build_policy(name, config):
    policies = {
        "baseline": BaselineRouting,
        "zonal": ZonalRouting,
        "adaptive": AdaptiveRouting,
    }
    key = str(name).strip().lower()
    if key not in policies:
        raise ValueError(f"Unknown routing policy: {name}")
    return policies[key](config)
