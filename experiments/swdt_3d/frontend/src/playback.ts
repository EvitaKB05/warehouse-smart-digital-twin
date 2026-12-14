export interface SimEvent {
  time_sec: number;
  kind: string;
  truck_id?: number;
  dock?: number;
  pallet?: number;
  storage_class?: string;
  zone?: string;
  damaged?: boolean;
  [key: string]: unknown;
}

export interface Move {
  start: number;
  end: number;
  forklift: number;
  from: string;
  to: string;
  pallet: number;
  storage_class: string;
  kind: "place" | "pick";
}

export interface TraceMetrics {
  t_cycle_mean_min: number;
  damage_rate: number;
  k_load: number;
  throughput: number;
  throughput_shipped: number;
  buffer_share: number;
  placed: number;
  generated: number;
  trucks: number;
  [key: string]: number | string | boolean | Record<string, number>;
}

export interface TraceMeta {
  policy: string;
  seed: number;
  duration_sec: number;
  warmup_sec: number;
  forklifts: number;
  rate_per_hour: number;
  p_fragile: number;
  storage_zones: Record<string, number>;
  buffer_capacity: number;
  metrics: TraceMetrics;
}

export interface Trace {
  meta: TraceMeta;
  events: SimEvent[];
  moves: Move[];
}

export interface StoredPallet {
  pallet: number;
  zone: string;
  storageClass: string;
  damaged: boolean;
  time: number;
}

export interface Incident {
  pallet: number;
  zone: string;
  storageClass: string;
  time: number;
}

export interface Snapshot {
  time: number;
  trucksArrived: number;
  activeTrucks: Map<number, number>;
  staging: Map<number, string>;
  stored: Map<number, StoredPallet>;
  shipped: number;
  damagedCount: number;
  incidents: Incident[];
  activeMoves: Map<number, Move>;
}

export class TracePlayer {
  readonly trace: Trace;
  private eventIndex = 0;
  private currentTime = -1;
  private trucksArrived = 0;
  private trucksAtDock = new Map<number, number>();
  private staging = new Map<number, string>();
  private stored = new Map<number, StoredPallet>();
  private shipped = 0;
  private damagedCount = 0;
  private incidents: Incident[] = [];

  constructor(trace: Trace) {
    this.trace = trace;
  }

  get duration(): number {
    return this.trace.meta.duration_sec;
  }

  get meta(): TraceMeta {
    return this.trace.meta;
  }

  private reset(): void {
    this.eventIndex = 0;
    this.currentTime = -1;
    this.trucksArrived = 0;
    this.trucksAtDock.clear();
    this.staging.clear();
    this.stored.clear();
    this.shipped = 0;
    this.damagedCount = 0;
    this.incidents = [];
  }

  private apply(event: SimEvent): void {
    if (event.kind === "truck_arrival") {
      this.trucksArrived += 1;
    } else if (event.kind === "dock_start" && event.truck_id !== undefined && event.dock !== undefined) {
      this.trucksAtDock.set(event.truck_id, event.dock);
    } else if (event.kind === "dock_end" && event.truck_id !== undefined) {
      this.trucksAtDock.delete(event.truck_id);
    } else if (event.kind === "pallet_unloaded" && event.pallet !== undefined && event.storage_class) {
      this.staging.set(event.pallet, event.storage_class);
    } else if (event.kind === "placement" && event.pallet !== undefined && event.zone && event.storage_class) {
      this.staging.delete(event.pallet);
      const damaged = Boolean(event.damaged);
      const stored: StoredPallet = {
        pallet: event.pallet,
        zone: event.zone,
        storageClass: event.storage_class,
        damaged,
        time: event.time_sec,
      };
      this.stored.set(event.pallet, stored);
      if (damaged) {
        this.damagedCount += 1;
        this.incidents.push({
          pallet: event.pallet,
          zone: event.zone,
          storageClass: event.storage_class,
          time: event.time_sec,
        });
      }
    } else if (event.kind === "shipment" && event.pallet !== undefined) {
      this.stored.delete(event.pallet);
      this.shipped += 1;
    }
  }

  seek(time: number): Snapshot {
    const clamped = Math.max(0, Math.min(time, this.duration));
    if (clamped < this.currentTime) {
      this.reset();
    }
    this.currentTime = clamped;
    const events = this.trace.events;
    while (this.eventIndex < events.length && events[this.eventIndex].time_sec <= clamped) {
      this.apply(events[this.eventIndex]);
      this.eventIndex += 1;
    }
    const activeMoves = new Map<number, Move>();
    for (const move of this.trace.moves) {
      if (move.start > clamped) break;
      if (move.end >= clamped) {
        const existing = activeMoves.get(move.forklift);
        if (!existing || existing.start <= move.start) {
          activeMoves.set(move.forklift, move);
        }
      }
    }
    return {
      time: clamped,
      trucksArrived: this.trucksArrived,
      activeTrucks: new Map(this.trucksAtDock),
      staging: new Map(this.staging),
      stored: new Map(this.stored),
      shipped: this.shipped,
      damagedCount: this.damagedCount,
      incidents: this.incidents.slice(),
      activeMoves,
    };
  }
}
