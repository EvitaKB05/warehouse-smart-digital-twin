import "./style.css";
import { WarehouseScene } from "./scene";
import { TracePlayer, type Snapshot, type Trace, type TraceMeta } from "./playback";
import { CLASS_LABELS } from "./layout";

type Policy = "baseline" | "zonal" | "adaptive";

const POLICIES: Policy[] = ["baseline", "zonal", "adaptive"];
const SPEEDS = [30, 60, 120, 300];

function el<T extends HTMLElement>(id: string): T {
  return document.getElementById(id) as T;
}

function fmt(value: number, digits = 2): string {
  return value.toFixed(digits).replace(".", ",");
}

function formatTime(seconds: number): string {
  const total = Math.max(0, Math.floor(seconds));
  const hours = Math.floor(total / 3600);
  const minutes = Math.floor((total % 3600) / 60);
  const secs = total % 60;
  return [hours, minutes, secs].map((part) => String(part).padStart(2, "0")).join(":");
}

async function fetchTrace(policy: Policy): Promise<Trace> {
  const response = await fetch(`traces/trace_${policy}.json`);
  if (!response.ok) {
    throw new Error(`Не удалось загрузить трассу ${policy}`);
  }
  return (await response.json()) as Trace;
}

async function main(): Promise<void> {
  const params = new URLSearchParams(window.location.search);
  const requestedPolicy = params.get("policy") as Policy | null;
  const initialPolicy: Policy = requestedPolicy && POLICIES.includes(requestedPolicy) ? requestedPolicy : "adaptive";
  const initialTime = Number(params.get("t") ?? params.get("time") ?? "0");
  const initialSpeed = Number(params.get("speed") ?? "120");
  const paused = params.get("paused") === "1" || initialSpeed === 0;
  const cameraPreset = params.get("cam") ?? "overview";

  const traces: Partial<Record<Policy, Trace>> = {};
  await Promise.all(
    POLICIES.map(async (policy) => {
      traces[policy] = await fetchTrace(policy);
    })
  );

  let currentPolicy: Policy = initialPolicy;
  let player = new TracePlayer(traces[currentPolicy]!);
  let currentTime = Number.isFinite(initialTime) ? Math.max(0, Math.min(initialTime, player.duration)) : 0;
  let playing = !paused;
  let speed = SPEEDS.includes(initialSpeed) ? initialSpeed : 120;
  let lastTimestamp = 0;

  const canvas = el<HTMLCanvasElement>("scene");
  const labels = el<HTMLDivElement>("labels");
  const scene = new WarehouseScene(canvas, labels);
  scene.setCapacities(player.meta.storage_zones, player.meta.buffer_capacity);
  scene.setCameraPreset(cameraPreset);

  const clock = el<HTMLDivElement>("clock");
  const playButton = el<HTMLButtonElement>("play-btn");
  const seek = el<HTMLInputElement>("seek");
  const policySwitch = el<HTMLDivElement>("policy-switch");
  const speedGroup = el<HTMLDivElement>("speed-group");
  const incidentList = el<HTMLDivElement>("incident-list");

  const metaRate = el<HTMLElement>("meta-rate");
  const metaForklifts = el<HTMLElement>("meta-forklifts");
  const metaFragile = el<HTMLElement>("meta-fragile");
  const kpiTcycle = el<HTMLElement>("kpi-tcycle");
  const kpiDamage = el<HTMLElement>("kpi-damage");
  const kpiKload = el<HTMLElement>("kpi-kload");
  const kpiThroughput = el<HTMLElement>("kpi-throughput");

  const liveTrucks = el<HTMLElement>("live-trucks");
  const livePlaced = el<HTMLElement>("live-placed");
  const liveBuffer = el<HTMLElement>("live-buffer");
  const liveDamaged = el<HTMLElement>("live-damaged");
  const liveShipped = el<HTMLElement>("live-shipped");

  function updateMeta(meta: TraceMeta): void {
    metaRate.textContent = `${fmt(meta.rate_per_hour, 1)} маш./ч`;
    metaForklifts.textContent = String(meta.forklifts);
    metaFragile.textContent = `${Math.round(meta.p_fragile * 100)} %`;
    const metrics = meta.metrics;
    kpiTcycle.innerHTML = `${fmt(metrics.t_cycle_mean_min, 1)} <small>мин</small>`;
    kpiDamage.innerHTML = `${fmt(metrics.damage_rate * 100, 2)} <small>%</small>`;
    kpiKload.textContent = fmt(metrics.k_load, 3);
    kpiThroughput.innerHTML = `${fmt(metrics.throughput, 1)} <small>пал/ч</small>`;
  }

  function updateIncidents(snapshot: Snapshot): void {
    const list = snapshot.incidents.slice(-5).reverse();
    if (list.length === 0) {
      incidentList.innerHTML = '<div class="incident-empty">Инцидентов пока нет</div>';
      return;
    }
    incidentList.innerHTML = list
      .map(
        (incident) =>
          `<div class="incident-row"><span>${formatTime(incident.time)}</span><b>${CLASS_LABELS[incident.storageClass] ?? incident.storageClass}</b><em>${incident.zone}</em></div>`
      )
      .join("");
  }

  function renderCurrent(): void {
    const snapshot = player.seek(currentTime);
    scene.update(snapshot);
    scene.render();

    liveTrucks.textContent = String(snapshot.activeTrucks.size);
    livePlaced.textContent = String(snapshot.stored.size);
    liveBuffer.textContent = String(
      Array.from(snapshot.stored.values()).filter((pallet) => pallet.zone === "buffer").length
    );
    liveDamaged.textContent = String(snapshot.damagedCount);
    liveShipped.textContent = String(snapshot.shipped);

    clock.textContent = `${formatTime(currentTime)} / ${formatTime(player.duration)}`;
    seek.max = String(Math.round(player.duration));
    seek.value = String(Math.round(currentTime));
    playButton.textContent = playing ? "Пауза" : "Запуск";
    updateIncidents(snapshot);
  }

  function selectPolicy(policy: Policy): void {
    if (policy === currentPolicy || !traces[policy]) return;
    currentPolicy = policy;
    player = new TracePlayer(traces[policy]!);
    currentTime = Math.min(currentTime, player.duration);
    scene.setCapacities(player.meta.storage_zones, player.meta.buffer_capacity);
    updateMeta(player.meta);
    for (const button of Array.from(policySwitch.querySelectorAll<HTMLButtonElement>("button"))) {
      button.classList.toggle("active", button.dataset.policy === policy);
    }
    renderCurrent();
  }

  for (const button of Array.from(policySwitch.querySelectorAll<HTMLButtonElement>("button"))) {
    button.addEventListener("click", () => selectPolicy(button.dataset.policy as Policy));
  }
  for (const button of Array.from(policySwitch.querySelectorAll<HTMLButtonElement>("button"))) {
    button.classList.toggle("active", button.dataset.policy === currentPolicy);
  }

  for (const button of Array.from(speedGroup.querySelectorAll<HTMLButtonElement>("button"))) {
    button.classList.toggle("active", Number(button.dataset.speed) === speed);
    button.addEventListener("click", () => {
      speed = Number(button.dataset.speed);
      for (const other of Array.from(speedGroup.querySelectorAll<HTMLButtonElement>("button"))) {
        other.classList.toggle("active", other === button);
      }
    });
  }

  for (const button of Array.from(document.querySelectorAll<HTMLButtonElement>("[data-cam]"))) {
    button.addEventListener("click", () => scene.setCameraPreset(button.dataset.cam ?? "overview"));
  }

  playButton.addEventListener("click", () => {
    if (currentTime >= player.duration) {
      currentTime = 0;
    }
    playing = !playing;
    lastTimestamp = 0;
    renderCurrent();
  });

  seek.addEventListener("input", () => {
    currentTime = Number(seek.value);
    playing = false;
    renderCurrent();
  });

  updateMeta(player.meta);
  renderCurrent();

  function loop(timestamp: number): void {
    requestAnimationFrame(loop);
    if (lastTimestamp === 0) lastTimestamp = timestamp;
    const dt = Math.min(0.12, (timestamp - lastTimestamp) / 1000);
    lastTimestamp = timestamp;
    if (playing) {
      currentTime += dt * speed;
      if (currentTime >= player.duration) {
        currentTime = player.duration;
        playing = false;
      }
    }
    renderCurrent();
  }
  requestAnimationFrame(loop);
}

main().catch((error) => {
  const message = String(error);
  document.body.insertAdjacentHTML("beforeend", `<pre style="color:#f87171;padding:24px">${message}</pre>`);
});
