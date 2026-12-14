from dataclasses import dataclass, field


@dataclass(slots=True)
class Pallet:
    id: int
    storage_class: str
    category: str
    fragile: bool
    temp_req: str
    hazardous: bool
    oversized: bool
    priority: int
    shelf_life_days: int
    arrival_time: float
    damage_u: float
    place_time: float | None = None
    zone: str | None = None
    damaged: bool = False


@dataclass(slots=True)
class StorageZone:
    name: str
    capacity: int
    kind: str = "storage"
    load: int = 0

    @property
    def free(self):
        return self.capacity - self.load

    @property
    def is_full(self):
        return self.load >= self.capacity

    @property
    def load_ratio(self):
        return self.load / self.capacity if self.capacity else 0.0


@dataclass(slots=True)
class Truck:
    id: int
    arrival_time: float
    pallet_count: int


@dataclass(slots=True)
class Forklift:
    id: int


@dataclass(slots=True)
class SimulationResult:
    metrics: dict
    events: list = field(default_factory=list)
