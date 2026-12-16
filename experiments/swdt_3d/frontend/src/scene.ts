import * as THREE from "three";
import { TrackballControls } from "three/addons/controls/TrackballControls.js";
import { CSS2DObject, CSS2DRenderer } from "three/addons/renderers/CSS2DRenderer.js";
import {
  ZONE_DEFS,
  STORAGE_ZONES,
  RECEIVING_DOCKS,
  SHIPPING_DOCKS,
  FORKLIFT_PARKING,
  CLASS_COLORS,
  type ZoneDef,
} from "./layout";
import type { Move, Snapshot } from "./playback";

interface ZoneVisual {
  def: ZoneDef;
  material: THREE.MeshStandardMaterial;
  label: HTMLElement;
  lastText: string;
}

export class WarehouseScene {
  private scene = new THREE.Scene();
  private camera: THREE.PerspectiveCamera;
  private renderer: THREE.WebGLRenderer;
  private labelRenderer: CSS2DRenderer;
  private controls: TrackballControls;
  private zoneVisuals = new Map<string, ZoneVisual>();
  private zonePads: THREE.Mesh[] = [];
  private forklifts: THREE.Group[] = [];
  private trucks: THREE.Group[] = [];
  private palletMesh: THREE.InstancedMesh;
  private palletMax = 800;
  private markers: THREE.Mesh[] = [];
  private selectionOutline: THREE.LineSegments;
  private selectedZone: string | null = null;
  private dummy = new THREE.Object3D();
  private tmpColor = new THREE.Color();
  private raycaster = new THREE.Raycaster();
  private pointerDown = new THREE.Vector2();
  private flight:
    | {
        startPos: THREE.Vector3;
        endPos: THREE.Vector3;
        startTarget: THREE.Vector3;
        endTarget: THREE.Vector3;
        startTime: number;
        duration: number;
      }
    | null = null;
  onZoneFocus?: (zone: string) => void;

  constructor(canvas: HTMLCanvasElement, labelContainer: HTMLElement) {
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.5));
    this.renderer.setSize(window.innerWidth, window.innerHeight);
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;

    this.labelRenderer = new CSS2DRenderer({ element: labelContainer });
    this.labelRenderer.setSize(window.innerWidth, window.innerHeight);

    this.camera = new THREE.PerspectiveCamera(46, window.innerWidth / window.innerHeight, 0.1, 220);

    this.scene.background = new THREE.Color(0x08101d);
    this.scene.fog = new THREE.Fog(0x08101d, 85, 155);

    const hemi = new THREE.HemisphereLight(0xdbeafe, 0x0b1320, 1.6);
    this.scene.add(hemi);
    const dir = new THREE.DirectionalLight(0xffffff, 1.7);
    dir.position.set(36, 56, 28);
    this.scene.add(dir);

    this.controls = new TrackballControls(this.camera, canvas);
    this.controls.rotateSpeed = 3.0;
    this.controls.zoomSpeed = 1.2;
    this.controls.panSpeed = 0.8;
    this.controls.staticMoving = false;
    this.controls.dynamicDampingFactor = 0.12;
    this.controls.minDistance = 2;
    this.controls.maxDistance = 140;
    this.controls.handleResize();

    this.buildFloor();
    this.buildZones();
    this.buildDocks();
    this.buildTrucks();
    this.buildForklifts();

    const selectionGeometry = new THREE.EdgesGeometry(new THREE.BoxGeometry(1, 0.14, 1));
    this.selectionOutline = new THREE.LineSegments(
      selectionGeometry,
      new THREE.LineBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.95 })
    );
    this.selectionOutline.visible = false;
    this.scene.add(this.selectionOutline);

    this.setCameraPreset("overview", true);
    canvas.addEventListener("pointerdown", this.handlePointerDown);
    canvas.addEventListener("pointerup", this.handlePointerUp);

    const palletGeometry = new THREE.BoxGeometry(0.62, 0.42, 0.62);
    const palletMaterial = new THREE.MeshStandardMaterial({ roughness: 0.82, metalness: 0.04 });
    this.palletMesh = new THREE.InstancedMesh(palletGeometry, palletMaterial, this.palletMax);
    this.palletMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    this.palletMesh.setColorAt(0, this.tmpColor.set(0xffffff));
    this.palletMesh.count = 0;
    this.scene.add(this.palletMesh);

    const markerGeometry = new THREE.RingGeometry(0.5, 0.82, 28);
    for (let i = 0; i < 6; i += 1) {
      const markerMaterial = new THREE.MeshBasicMaterial({
        color: 0xff3b30,
        transparent: true,
        opacity: 0.85,
        side: THREE.DoubleSide,
      });
      const marker = new THREE.Mesh(markerGeometry, markerMaterial);
      marker.rotation.x = -Math.PI / 2;
      marker.visible = false;
      this.scene.add(marker);
      this.markers.push(marker);
    }

    window.addEventListener("resize", this.resize);
  }

  private buildFloor(): void {
    const floorGeometry = new THREE.PlaneGeometry(64, 44);
    const floorMaterial = new THREE.MeshStandardMaterial({ color: 0x101c2e, roughness: 0.96, metalness: 0.02 });
    const floor = new THREE.Mesh(floorGeometry, floorMaterial);
    floor.rotation.x = -Math.PI / 2;
    floor.position.y = 0;
    this.scene.add(floor);

    const points: number[] = [];
    for (let x = -32; x <= 32; x += 4) {
      points.push(x, 0.015, -20, x, 0.015, 20);
    }
    for (let z = -20; z <= 20; z += 4) {
      points.push(-32, 0.015, z, 32, 0.015, z);
    }
    const gridGeometry = new THREE.BufferGeometry();
    gridGeometry.setAttribute("position", new THREE.Float32BufferAttribute(points, 3));
    const grid = new THREE.LineSegments(
      gridGeometry,
      new THREE.LineBasicMaterial({ color: 0x203550, transparent: true, opacity: 0.55 })
    );
    this.scene.add(grid);

    const border = new THREE.LineSegments(
      new THREE.EdgesGeometry(new THREE.BoxGeometry(64, 0.1, 44)),
      new THREE.LineBasicMaterial({ color: 0x2f4f74 })
    );
    border.position.y = 0.05;
    this.scene.add(border);
  }

  private addLabel(text: string, x: number, y: number, z: number, className = "zone-label"): HTMLElement {
    const element = document.createElement("div");
    element.className = className;
    element.innerHTML = `<b>${text}</b>`;
    const object = new CSS2DObject(element);
    object.position.set(x, y, z);
    this.scene.add(object);
    return element;
  }

  private buildZones(): void {
    for (const def of Object.values(ZONE_DEFS)) {
      const geometry = new THREE.BoxGeometry(def.w, 0.08, def.d);
      const opacity = def.kind === "functional" ? 0.2 : 0.28;
      const material = new THREE.MeshStandardMaterial({
        color: def.color,
        transparent: true,
        opacity,
        roughness: 0.9,
        metalness: 0.02,
      });
      const pad = new THREE.Mesh(geometry, material);
      pad.position.set(def.x, 0.04, def.z);
      pad.userData.zone = def.name;
      this.zonePads.push(pad);
      this.scene.add(pad);

      const edges = new THREE.LineSegments(
        new THREE.EdgesGeometry(geometry),
        new THREE.LineBasicMaterial({ color: def.color, transparent: true, opacity: 0.95 })
      );
      edges.position.copy(pad.position);
      this.scene.add(edges);

      const label = this.addLabel(def.label, def.x, 1.15, def.z);
      if (def.kind !== "functional") {
        label.innerHTML = `<b>${def.label}</b><span>0 / 0</span>`;
      }
      this.zoneVisuals.set(def.name, { def, material, label, lastText: "" });

      if (def.kind === "storage") {
        this.addRacks(def);
      }
    }
  }

  private addRacks(def: ZoneDef): void {
    const material = new THREE.MeshStandardMaterial({ color: 0x3d5370, roughness: 0.8, metalness: 0.3 });
    const rows = [-0.28, 0.28];
    for (const shift of rows) {
      const z = def.z + def.d * shift;
      const beam = new THREE.Mesh(new THREE.BoxGeometry(def.w - 1.4, 0.12, 0.16), material);
      beam.position.set(def.x, 1.45, z);
      this.scene.add(beam);
      const postGeometry = new THREE.BoxGeometry(0.14, 1.45, 0.14);
      const positions = [-1, 1];
      for (const side of positions) {
        const post = new THREE.Mesh(postGeometry, material);
        post.position.set(def.x + side * (def.w / 2 - 0.9), 0.725, z);
        this.scene.add(post);
      }
    }
  }

  private buildDocks(): void {
    for (const dock of RECEIVING_DOCKS) {
      const pad = new THREE.Mesh(
        new THREE.BoxGeometry(4, 0.09, 4),
        new THREE.MeshStandardMaterial({ color: 0x1f4c75, transparent: true, opacity: 0.75, roughness: 0.8 })
      );
      pad.position.set(dock.x, 0.045, dock.z);
      this.scene.add(pad);
      const edges = new THREE.LineSegments(
        new THREE.EdgesGeometry(new THREE.BoxGeometry(4, 0.1, 4)),
        new THREE.LineBasicMaterial({ color: 0x4ea8ff })
      );
      edges.position.set(dock.x, 0.09, dock.z);
      this.scene.add(edges);
    }
    this.addLabel("Приёмка · 3 дока", -29, 2.4, 14.8, "area-label");

    for (const dock of SHIPPING_DOCKS) {
      const pad = new THREE.Mesh(
        new THREE.BoxGeometry(4, 0.09, 3.6),
        new THREE.MeshStandardMaterial({ color: 0x235a44, transparent: true, opacity: 0.75, roughness: 0.8 })
      );
      pad.position.set(dock.x, 0.045, dock.z);
      this.scene.add(pad);
      const edges = new THREE.LineSegments(
        new THREE.EdgesGeometry(new THREE.BoxGeometry(4, 0.1, 3.6)),
        new THREE.LineBasicMaterial({ color: 0x4ade80 })
      );
      edges.position.set(dock.x, 0.09, dock.z);
      this.scene.add(edges);
    }
    this.addLabel("Отгрузка · 2 дока", 27, 2.2, 19.0, "area-label");
  }

  private buildTrucks(): void {
    for (const dock of RECEIVING_DOCKS) {
      const group = new THREE.Group();
      const cargo = new THREE.Mesh(
        new THREE.BoxGeometry(2.3, 2.1, 2.1),
        new THREE.MeshStandardMaterial({ color: 0xdbe7f3, roughness: 0.6 })
      );
      cargo.position.set(0, 1.15, 0);
      group.add(cargo);
      const cab = new THREE.Mesh(
        new THREE.BoxGeometry(1.2, 1.55, 1.9),
        new THREE.MeshStandardMaterial({ color: 0x2f7dd1, roughness: 0.5 })
      );
      cab.position.set(-1.75, 0.88, 0);
      group.add(cab);
      group.position.set(dock.x, 0, dock.z);
      group.visible = false;
      this.scene.add(group);
      this.trucks.push(group);
    }
  }

  private buildForklifts(): void {
    for (let i = 0; i < FORKLIFT_PARKING.length; i += 1) {
      const group = new THREE.Group();
      const body = new THREE.Mesh(
        new THREE.BoxGeometry(1.05, 0.46, 1.45),
        new THREE.MeshStandardMaterial({ color: 0xf59e0b, roughness: 0.55 })
      );
      body.position.set(0, 0.5, 0);
      group.add(body);
      const cabin = new THREE.Mesh(
        new THREE.BoxGeometry(0.72, 0.55, 0.72),
        new THREE.MeshStandardMaterial({ color: 0x1f2937, roughness: 0.6 })
      );
      cabin.position.set(0, 0.98, -0.15);
      group.add(cabin);
      const mast = new THREE.Mesh(
        new THREE.BoxGeometry(0.75, 1.1, 0.12),
        new THREE.MeshStandardMaterial({ color: 0x334155, metalness: 0.5, roughness: 0.4 })
      );
      mast.position.set(0, 0.95, 0.68);
      group.add(mast);
      const forkMaterial = new THREE.MeshStandardMaterial({ color: 0x94a3b8, metalness: 0.7, roughness: 0.3 });
      for (const side of [-0.25, 0.25]) {
        const fork = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.08, 1.0), forkMaterial);
        fork.position.set(side, 0.2, 1.15);
        group.add(fork);
      }
      const parking = FORKLIFT_PARKING[i];
      group.position.set(parking.x, 0, parking.z);
      this.scene.add(group);
      this.forklifts.push(group);
    }
  }

  private getZonePoint(name: string): { x: number; z: number } {
    if (name === "shipping") {
      return { x: 27, z: 14 };
    }
    if (name === "receiving") {
      return { x: -29, z: 0 };
    }
    const def = ZONE_DEFS[name];
    return def ? { x: def.x, z: def.z } : { x: 0, z: 0 };
  }

  private slotPosition(def: ZoneDef, index: number): { x: number; z: number } {
    const margin = 0.7;
    const cell = 0.88;
    const cols = Math.max(1, Math.floor((def.w - margin * 2) / cell));
    const rows = Math.max(1, Math.floor((def.d - margin * 2) / cell));
    const total = cols * rows;
    const slot = index % total;
    const col = slot % cols;
    const row = Math.floor(slot / cols);
    const usableW = def.w - margin * 2;
    const usableD = def.d - margin * 2;
    return {
      x: def.x - def.w / 2 + margin + (col + 0.5) * (usableW / cols),
      z: def.z - def.d / 2 + margin + (row + 0.5) * (usableD / rows),
    };
  }

  private setPalletInstance(index: number, x: number, y: number, z: number, color: number): void {
    this.dummy.position.set(x, y, z);
    this.dummy.rotation.set(0, 0, 0);
    this.dummy.scale.set(1, 1, 1);
    this.dummy.updateMatrix();
    this.palletMesh.setMatrixAt(index, this.dummy.matrix);
    this.palletMesh.setColorAt(index, this.tmpColor.set(color));
  }

  update(snapshot: Snapshot): void {
    const storedByZone = new Map<string, number[]>();
    for (const zone of Object.keys(ZONE_DEFS)) {
      storedByZone.set(zone, []);
    }
    for (const pallet of snapshot.stored.values()) {
      if (pallet.zone === "staging" || pallet.zone === "picking") {
        continue;
      }
      if (!storedByZone.has(pallet.zone)) {
        storedByZone.set(pallet.zone, []);
      }
      storedByZone.get(pallet.zone)!.push(pallet.pallet);
    }

    let instanceIndex = 0;
    const carriedPallets = new Set<number>();
    const palletPositions = new Map<number, { x: number; z: number }>();

    for (let i = 0; i < this.forklifts.length; i += 1) {
      const forklift = this.forklifts[i];
      const parking = FORKLIFT_PARKING[i % FORKLIFT_PARKING.length];
      const move = snapshot.activeMoves.get(i);
      if (!move) {
        forklift.position.set(parking.x, 0, parking.z);
        forklift.rotation.y = Math.PI / 2;
        continue;
      }
      const from = this.getZonePoint(move.from);
      const to = this.getZonePoint(move.to);
      const duration = Math.max(0.001, move.end - move.start);
      const t = Math.max(0, Math.min(1, (snapshot.time - move.start) / duration));
      const x = from.x + (to.x - from.x) * t;
      const z = from.z + (to.z - from.z) * t;
      forklift.position.set(x, 0, z);
      forklift.rotation.y = Math.atan2(to.x - from.x, to.z - from.z);
      if (move.start <= snapshot.time && snapshot.time <= move.end) {
        carriedPallets.add(move.pallet);
        const color = CLASS_COLORS[move.storage_class] ?? 0xffffff;
        const length = Math.hypot(to.x - from.x, to.z - from.z) || 1;
        const dx = (to.x - from.x) / length;
        const dz = (to.z - from.z) / length;
        if (instanceIndex < this.palletMax) {
          this.setPalletInstance(
            instanceIndex,
            x + dx * 0.95,
            0.72,
            z + dz * 0.95,
            color
          );
          instanceIndex += 1;
        }
      }
    }

    const stagingPallets = Array.from(snapshot.staging.entries())
      .filter(([pallet]) => !carriedPallets.has(pallet))
      .sort((a, b) => a[0] - b[0]);
    const stagingDef = ZONE_DEFS.staging;
    for (let idx = 0; idx < stagingPallets.length; idx += 1) {
      const [pallet, storageClass] = stagingPallets[idx];
      if (instanceIndex >= this.palletMax) break;
      const pos = this.slotPosition(stagingDef, idx);
      this.setPalletInstance(instanceIndex, pos.x, 0.32, pos.z, CLASS_COLORS[storageClass] ?? 0xffffff);
      palletPositions.set(pallet, pos);
      instanceIndex += 1;
    }

    for (const zone of STORAGE_ZONES.concat("buffer")) {
      const def = ZONE_DEFS[zone];
      const ids = (storedByZone.get(zone) ?? []).filter((pallet) => !carriedPallets.has(pallet));
      const storedList = ids
        .map((pallet) => snapshot.stored.get(pallet)!)
        .sort((a, b) => a.time - b.time);
      for (let idx = 0; idx < storedList.length; idx += 1) {
        const pallet = storedList[idx];
        if (instanceIndex >= this.palletMax) break;
        const pos = this.slotPosition(def, idx);
        const color = pallet.damaged ? 0xff2f2f : CLASS_COLORS[pallet.storageClass] ?? 0xffffff;
        this.setPalletInstance(instanceIndex, pos.x, 0.32, pos.z, color);
        palletPositions.set(pallet.pallet, pos);
        instanceIndex += 1;
      }
    }

    this.palletMesh.count = instanceIndex;
    this.palletMesh.instanceMatrix.needsUpdate = true;
    if (this.palletMesh.instanceColor) {
      this.palletMesh.instanceColor.needsUpdate = true;
    }

    for (let i = 0; i < this.trucks.length; i += 1) {
      this.trucks[i].visible = Array.from(snapshot.activeTrucks.values()).includes(i);
    }

    for (let i = 0; i < this.markers.length; i += 1) {
      this.markers[i].visible = false;
    }
    const recent = snapshot.incidents
      .filter((incident) => snapshot.time >= incident.time && snapshot.time - incident.time <= 240)
      .slice(-this.markers.length);
    for (let i = 0; i < recent.length; i += 1) {
      const incident = recent[i];
      const pos = palletPositions.get(incident.pallet) ?? this.getZonePoint(incident.zone);
      const marker = this.markers[i];
      marker.visible = true;
      marker.position.set(pos.x, 1.05, pos.z);
      const pulse = 1 + 0.22 * Math.sin(snapshot.time * 0.8 + i);
      marker.scale.setScalar(pulse);
      (marker.material as THREE.MeshBasicMaterial).opacity = 0.55 + 0.25 * Math.sin(snapshot.time * 0.8);
    }

    this.updateZoneLabels(snapshot, storedByZone);
  }

  private updateZoneLabels(snapshot: Snapshot, storedByZone: Map<string, number[]>): void {
    for (const [name, visual] of this.zoneVisuals.entries()) {
      const def = visual.def;
      if (!def) continue;
      let text = "";
      if (def.kind === "storage" || def.kind === "buffer") {
        const load = snapshot.stored.size
          ? Array.from(snapshot.stored.values()).filter((pallet) => pallet.zone === name).length
          : (storedByZone.get(name)?.length ?? 0);
        const capacity = this.getCapacity(name);
        text = `<b>${def.label}</b><span>${load} / ${capacity}</span>`;
        const ratio = capacity > 0 ? load / capacity : 0;
        let opacity = 0.22 + Math.min(0.3, ratio * 0.32);
        if (this.selectedZone) {
          opacity = this.selectedZone === name ? 0.5 : opacity * 0.55;
        }
        visual.material.opacity = opacity;
      } else if (name === "staging") {
        text = `<b>${def.label}</b><span>${snapshot.staging.size} / 30</span>`;
      }
      if (text && text !== visual.lastText) {
        visual.label.innerHTML = text;
        visual.lastText = text;
      }
    }
  }

  private capacityCache = new Map<string, number>();

  setCapacities(zones: Record<string, number>, buffer: number): void {
    this.capacityCache.clear();
    for (const [name, cap] of Object.entries(zones)) {
      this.capacityCache.set(name, cap);
    }
    this.capacityCache.set("buffer", buffer);
  }

  private getCapacity(name: string): number {
    if (this.capacityCache.has(name)) return this.capacityCache.get(name)!;
    const fallback: Record<string, number> = {
      ambient: 120,
      fragile: 45,
      chilled: 55,
      hazardous: 25,
      oversized: 25,
      buffer: 40,
    };
    return fallback[name] ?? 0;
  }

  setCameraPreset(name: string, immediate = false): void {
    const presets: Record<string, { pos: THREE.Vector3; target: THREE.Vector3 }> = {
      top: { pos: new THREE.Vector3(0, 62, 0.01), target: new THREE.Vector3(0, 0, 0) },
      fragile: { pos: new THREE.Vector3(0, 19, 28), target: new THREE.Vector3(0, 0, 8) },
      overview: { pos: new THREE.Vector3(48, 37, 51), target: new THREE.Vector3(0, 0, 0) },
    };
    const preset = presets[name] ?? presets.overview;
    this.selectedZone = null;
    this.updateSelectionVisual();
    if (immediate) {
      this.camera.position.copy(preset.pos);
      this.controls.target.copy(preset.target);
      this.controls.update();
    } else {
      this.flyTo(preset.pos, preset.target, 650);
    }
  }

  focusZone(name: string, mode: "zone" | "inside" = "zone"): void {
    const def = ZONE_DEFS[name];
    if (!def) return;
    const target = new THREE.Vector3(def.x, mode === "inside" ? 0.6 : 0.5, def.z);
    let position: THREE.Vector3;
    if (mode === "inside") {
      position = new THREE.Vector3(
        def.x - def.w * 0.33,
        2.4,
        def.z - def.d * 0.33
      );
    } else {
      const span = Math.max(def.w, def.d);
      const distance = span * 1.05 + 8;
      position = new THREE.Vector3(
        def.x + distance * 0.75,
        8 + span * 0.55,
        def.z + distance * 0.85
      );
    }
    this.selectedZone = name;
    this.updateSelectionVisual();
    this.flyTo(position, target, 700);
  }

  private flyTo(position: THREE.Vector3, target: THREE.Vector3, duration: number): void {
    this.flight = {
      startPos: this.camera.position.clone(),
      endPos: position.clone(),
      startTarget: this.controls.target.clone(),
      endTarget: target.clone(),
      startTime: performance.now(),
      duration,
    };
  }

  private updateFlight(): void {
    if (!this.flight) return;
    const elapsed = performance.now() - this.flight.startTime;
    const t = Math.max(0, Math.min(1, elapsed / this.flight.duration));
    const ease = t * t * (3 - 2 * t);
    this.camera.position.lerpVectors(this.flight.startPos, this.flight.endPos, ease);
    this.controls.target.lerpVectors(this.flight.startTarget, this.flight.endTarget, ease);
    if (t >= 1) {
      this.flight = null;
    }
  }

  private updateSelectionVisual(): void {
    for (const [name, visual] of this.zoneVisuals.entries()) {
      const selected = this.selectedZone === name;
      visual.material.emissive.setHex(selected ? visual.def.color : 0x000000);
      visual.material.emissiveIntensity = selected ? 0.55 : 0;
      visual.label.classList.toggle("selected", selected);
    }
    if (this.selectedZone && ZONE_DEFS[this.selectedZone]) {
      const def = ZONE_DEFS[this.selectedZone];
      this.selectionOutline.scale.set(def.w + 0.4, 1, def.d + 0.4);
      this.selectionOutline.position.set(def.x, 0.14, def.z);
      this.selectionOutline.visible = true;
    } else {
      this.selectionOutline.visible = false;
    }
  }

  private handlePointerDown = (event: PointerEvent): void => {
    this.pointerDown.set(event.clientX, event.clientY);
  };

  private handlePointerUp = (event: PointerEvent): void => {
    if (Math.hypot(event.clientX - this.pointerDown.x, event.clientY - this.pointerDown.y) > 5) {
      return;
    }
    const rect = this.renderer.domElement.getBoundingClientRect();
    const ndc = new THREE.Vector2(
      ((event.clientX - rect.left) / rect.width) * 2 - 1,
      -((event.clientY - rect.top) / rect.height) * 2 + 1
    );
    this.raycaster.setFromCamera(ndc, this.camera);
    const hits = this.raycaster.intersectObjects(this.zonePads, false);
    if (hits.length > 0) {
      const zone = hits[0].object.userData.zone as string;
      this.focusZone(zone, "zone");
      this.onZoneFocus?.(zone);
    }
  };

  private resize = (): void => {
    this.camera.aspect = window.innerWidth / window.innerHeight;
    this.camera.updateProjectionMatrix();
    this.renderer.setSize(window.innerWidth, window.innerHeight);
    this.labelRenderer.setSize(window.innerWidth, window.innerHeight);
    this.controls.handleResize();
  };

  render(): void {
    this.updateFlight();
    this.controls.update();
    const distance = this.camera.position.distanceTo(this.controls.target);
    this.labelRenderer.domElement.style.opacity = distance < 9 ? "0.35" : "1";
    this.renderer.render(this.scene, this.camera);
    this.labelRenderer.render(this.scene, this.camera);
  }
}
