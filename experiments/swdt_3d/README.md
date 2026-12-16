# SWDT 3D — эксперимент по 3D-визуализации для ВКР

Ветка `swdt_test_sim` создана от ветки `coursework`. Код, конфигурации, тесты и документы курсовой не изменялись. Эксперимент лежит отдельно в `experiments/swdt_3d/`.

## Что сделано

Базовая 3D-визуализация склада на Three.js + TypeScript + Vite, которая проигрывает заранее записанную трассу существующей SimPy-модели:

- 10 операционных зон: приёмка с 3 доками, стейджинг, 5 подзон хранения, буфер, комплектация, отгрузка с 2 доками;
- погрузчики, машины у доков, паллеты по классам грузов, стеллажи, цветовая индикация загрузки зон;
- инциденты ущерба: красные метки на сцене и список последних инцидентов;
- переключение политик Baseline / Zonal / Adaptive;
- управление воспроизведением: пауза, таймлайн, скорость 30x / 60x / 120x / 300x;
- свободное вращение камеры по трём осям (TrackballControls), масштабирование и панорамирование;
- камеры: обзор, сверху, хрупкая зона;
- фокус на зоне: клик по зоне на складе или выбор из списка, плавный перелёт камеры, подсветка зоны и карточка с загрузкой по классам и инцидентами;
- режим «Внутри» для выбранной зоны: камера на высоте около 2,4 м внутри зоны;
- кнопка сброса камеры к общему виду.

Трассы записаны для пикового режима: интенсивность 5 машин в час, 4 погрузчика, доля хрупких грузов 0,30, длительность 4 часа, seed 1000. Для наглядности взяты три политики: Baseline, Zonal, Adaptive.

## Запуск

Из корня эксперимента:

```powershell
cd "C:\Users\cabel\OneDrive\Рабочий стол\warehouse-smart-digital-twin\warehouse-smart-digital-twin"
.\.venv\Scripts\python.exe experiments\swdt_3d\export_trace.py
cd experiments\swdt_3d\frontend
npm install
npm run build
npm run preview
```

Локальный адрес после запуска: `http://127.0.0.1:4173/`.

Для разработки вместо сборки:

```powershell
npm run dev
```

Адрес Vite: `http://127.0.0.1:5173/`.

Параметры URL для быстрого перехода к нужному кадру:

- `policy=baseline|zonal|adaptive`;
- `t=1200` — время в секундах;
- `paused=1` — пауза;
- `speed=30|60|120|300`;
- `cam=overview|top|fragile`;
- `zone=ambient|fragile|chilled|hazardous|oversized|buffer|staging|picking`;
- `inside=1` — режим просмотра внутри выбранной зоны.

Примеры:
- `http://127.0.0.1:4173/?policy=baseline&t=3060&paused=1&cam=overview`;
- `http://127.0.0.1:4173/?policy=adaptive&t=9800&paused=1&zone=fragile`;
- `http://127.0.0.1:4173/?policy=adaptive&t=9800&paused=1&zone=fragile&inside=1`.

Управление камерой: левая кнопка мыши — свободное вращение по трём осям, колесо — масштаб, правая кнопка — перенос, клик по зоне — фокус на зоне, кнопки «К зоне», «Внутри», «Сброс» в правой панели.

## Скриншоты

Сохранены в `experiments/swdt_3d/screenshots/`:

- `01_overview_adaptive.png` — общий вид склада, политика Adaptive, 2 ч 43 мин;
- `02_incident_baseline.png` — политика Baseline, инциденты ущерба в обычной зоне;
- `03_top_baseline.png` — вид сверху, видны паллеты и метки инцидентов;
- `04_fragile_adaptive.png` — приближение к хрупкой зоне, политика Adaptive;
- `05_buffer_zonal.png` — политика Zonal, паллеты в буфере при нулевом ущербе;
- `06_zone_focus_fragile.png` — фокус на хрупкой зоне с подсветкой и карточкой зоны;
- `07_inside_fragile.png` — режим просмотра внутри хрупкой зоны.

## Ссылка на демонстрацию в README

Локальная демонстрация: `http://127.0.0.1:4173/` (после `npm run build` и `npm run preview`).

Публичная демонстрация возможна через GitHub Pages, так как прототип статический и не требует Python-бэкенда. После публикации сборки:

```powershell
npm install -D gh-pages
npm run build
npx gh-pages -d dist
```

После включения GitHub Pages для ветки `gh-pages` ссылка будет такой:

`https://EvitaKB05.github.io/warehouse-smart-digital-twin/`

Если позже понадобится live-режим с работой Python-модели в реальном времени, GitHub Pages не подойдёт, потребуется отдельный хостинг с Python-сервером.

## Состав каталога

```text
experiments/swdt_3d/
  export_trace.py        выгрузка трасс из существующей SimPy-модели
  frontend/              Vite + TypeScript + Three.js
    public/traces/       JSON-трассы для трёх политик
    src/                 layout, playback, scene, main, style
  screenshots/           сохранённые скриншоты эксперимента
  README.md              это описание
```
