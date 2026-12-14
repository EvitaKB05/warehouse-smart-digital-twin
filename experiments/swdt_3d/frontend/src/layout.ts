export interface ZoneDef {
  name: string;
  label: string;
  x: number;
  z: number;
  w: number;
  d: number;
  color: number;
  kind: "storage" | "buffer" | "functional";
}

export const STORAGE_ZONES = ["ambient", "fragile", "chilled", "hazardous", "oversized"];

export const ZONE_DEFS: Record<string, ZoneDef> = {
  ambient: { name: "ambient", label: "Обычная зона", x: 0, z: -9, w: 16, d: 14, color: 0x5b9bd5, kind: "storage" },
  fragile: { name: "fragile", label: "Хрупкая зона", x: 0, z: 8, w: 16, d: 12, color: 0xed7d31, kind: "storage" },
  chilled: { name: "chilled", label: "Охлаждённая зона", x: 16, z: 8, w: 12, d: 12, color: 0x70ad47, kind: "storage" },
  hazardous: { name: "hazardous", label: "Опасные грузы", x: 16, z: -7, w: 12, d: 6, color: 0xc00000, kind: "storage" },
  oversized: { name: "oversized", label: "Крупногабарит", x: 16, z: -14.5, w: 12, d: 5, color: 0x8064a2, kind: "storage" },
  buffer: { name: "buffer", label: "Буфер", x: 27, z: 0, w: 6, d: 16, color: 0xffc000, kind: "buffer" },
  staging: { name: "staging", label: "Стейдинг", x: -18, z: 0, w: 8, d: 14, color: 0x8faadc, kind: "functional" },
  picking: { name: "picking", label: "Комплектация", x: -18, z: 14, w: 8, d: 6, color: 0x8faadc, kind: "functional" },
};

export const RECEIVING_DOCKS = [
  { name: "Док 1", x: -29, z: -10 },
  { name: "Док 2", x: -29, z: 0 },
  { name: "Док 3", x: -29, z: 10 },
];

export const SHIPPING_DOCKS = [
  { name: "Отгрузка 1", x: 27, z: 11.5 },
  { name: "Отгрузка 2", x: 27, z: 16.5 },
];

export const FORKLIFT_PARKING = [
  { x: -25, z: -17.2 },
  { x: -21, z: -17.2 },
  { x: -17, z: -17.2 },
  { x: -13, z: -17.2 },
];

export const CLASS_COLORS: Record<string, number> = {
  ambient: 0x5b9bd5,
  fragile: 0xed7d31,
  chilled: 0x70ad47,
  hazardous: 0xc00000,
  oversized: 0x8064a2,
};

export const CLASS_LABELS: Record<string, string> = {
  ambient: "Обычные",
  fragile: "Хрупкие",
  chilled: "Охлаждённые",
  hazardous: "Опасные",
  oversized: "Крупногабаритные",
};
