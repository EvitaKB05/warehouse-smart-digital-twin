from .entities import Pallet


class PalletGenerator:
    def __init__(self, config, rng):
        self.config = config
        self.rng = rng
        arrivals = config["arrivals"]
        self.pallets_mean = float(arrivals["pallets_mean"])
        self.pallets_std = float(arrivals["pallets_std"])
        probs = {
            "ambient": 1.0
            - float(arrivals["p_fragile"])
            - float(arrivals["p_chilled"])
            - float(arrivals["p_hazardous"])
            - float(arrivals["p_oversized"]),
            "fragile": float(arrivals["p_fragile"]),
            "chilled": float(arrivals["p_chilled"]),
            "hazardous": float(arrivals["p_hazardous"]),
            "oversized": float(arrivals["p_oversized"]),
        }
        if probs["ambient"] < 0:
            raise ValueError("Class probabilities sum to more than 1")
        self.probs = probs
        self.categories = config["classes"]["categories"]

    def draw_pallet_count(self):
        return max(1, int(round(self.rng.gauss(self.pallets_mean, self.pallets_std))))

    def draw_class(self):
        value = self.rng.random()
        cumulative = 0.0
        for storage_class, probability in self.probs.items():
            cumulative += probability
            if value <= cumulative:
                return storage_class
        return "ambient"

    def build_pallet(self, pallet_id, arrival_time):
        storage_class = self.draw_class()
        return Pallet(
            id=pallet_id,
            storage_class=storage_class,
            category=self.categories[storage_class],
            fragile=storage_class == "fragile",
            temp_req="chilled" if storage_class == "chilled" else "ambient",
            hazardous=storage_class == "hazardous",
            oversized=storage_class == "oversized",
            priority=self.rng.randint(1, 3),
            shelf_life_days=self.rng.randint(3, 30)
            if storage_class == "chilled"
            else self.rng.randint(30, 365),
            arrival_time=arrival_time,
            damage_u=self.rng.random(),
        )

    def generate_truck_pallets(self, truck_id, arrival_time, first_pallet_id):
        count = self.draw_pallet_count()
        pallets = [
            self.build_pallet(first_pallet_id + index, arrival_time)
            for index in range(count)
        ]
        return pallets
