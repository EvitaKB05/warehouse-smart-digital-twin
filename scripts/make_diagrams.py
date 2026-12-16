from pathlib import Path
import heapq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Polygon, Circle

ROOT = Path(__file__).resolve().parents[1]
FIGURES = ROOT / "data" / "figures"
BLACK = "#000000"
WHITE = "#FFFFFF"
LIGHT = "#EFEFEF"
GRAY = "#555555"


def setup():
    plt.rcParams.update({
        "font.family": "Times New Roman",
        "font.size": 9,
        "text.color": BLACK,
        "axes.edgecolor": BLACK,
        "savefig.facecolor": WHITE,
        "figure.facecolor": WHITE,
    })
    FIGURES.mkdir(parents=True, exist_ok=True)


def box(ax, x, y, w, h, text, fc=WHITE, fs=9, rounded=0.0, lw=1.1, bold=False):
    style = "round,pad=0.15,rounding_size=%.2f" % rounded if rounded > 0 else "square,pad=0.15"
    patch = FancyBboxPatch(
        (x, y), w, h, boxstyle=style, linewidth=lw, edgecolor=BLACK, facecolor=fc
    )
    ax.add_patch(patch)
    ax.text(
        x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
        fontweight="bold" if bold else "normal", color=BLACK, linespacing=1.15
    )
    return (x, y, w, h)


def diamond(ax, cx, cy, w, h, text, fs=8.5):
    points = [(cx, cy + h / 2), (cx + w / 2, cy), (cx, cy - h / 2), (cx - w / 2, cy)]
    ax.add_patch(Polygon(points, closed=True, facecolor=WHITE, edgecolor=BLACK, linewidth=1.2))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fs, color=BLACK, linespacing=1.1)


def poly_arrow(ax, points, label=None, label_pos=None, ls="-", fs=7.5, lw=1.1):
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    if len(points) > 2:
        ax.plot(xs[:-1], ys[:-1], color=BLACK, linewidth=lw, linestyle=ls, solid_capstyle="butt")
    arrow = FancyArrowPatch(
        points[-2], points[-1], arrowstyle="-|>", mutation_scale=10,
        linewidth=lw, color=BLACK, linestyle=ls, shrinkA=0, shrinkB=0
    )
    ax.add_patch(arrow)
    if label:
        lx, ly = label_pos if label_pos else ((points[-2][0] + points[-1][0]) / 2, (points[-2][1] + points[-1][1]) / 2)
        ax.text(lx, ly, label, ha="center", va="center", fontsize=fs, color=BLACK,
                bbox=dict(facecolor=WHITE, edgecolor="none", pad=1.0), linespacing=1.05)


def new_canvas(w, h, xlim, ylim):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.axis("off")
    return fig, ax


def save(fig, name):
    fig.savefig(FIGURES / name, dpi=300, bbox_inches="tight", facecolor=WHITE)
    plt.close(fig)


def structure_scheme():
    fig, ax = new_canvas(12.5, 6.9, (0, 120), (0, 68))
    ax.text(60, 65, "Структурная схема имитационной модели склада", ha="center", fontsize=13, fontweight="bold")

    box(ax, 2, 49, 17, 10, "Входящий поток\n(Пуассон, λ_вх)", fs=8.8)
    box(ax, 23, 49, 15, 10, "Приёмка\n3 дока", fs=9)
    box(ax, 42, 49, 15, 10, "Стейдинг\n30 паллет", fs=9)
    box(ax, 61, 49, 20, 10, "Блок маршрутизации\nBaseline / Zonal / Adaptive", fs=8.3)
    box(ax, 86, 48, 30, 13, "Подзоны хранения\nambient 120 · fragile 45\nchilled 55 · hazardous 25\noversized 25", fs=8.7)
    box(ax, 61, 29, 20, 9, "Буфер\n40 паллет", fs=9)
    box(ax, 86, 29, 30, 10, "Комплектация и упаковка\n20 паллет", fs=8.8)
    box(ax, 86, 9, 30, 10, "Отгрузка\n2 дока", fs=9)
    box(ax, 54, 9, 24, 9, "Выходной поток\n(отгруженные паллеты)", fs=8.3)
    box(ax, 2, 29, 17, 9, "Генератор атрибутов\nпаллет", fs=8.5)
    box(ax, 25, 29, 24, 9, "Погрузчики (2–6)\nобщий пул перемещений", fs=8.2)
    box(ax, 2, 9, 40, 10, "Сбор и обработка метрик\nT_цикл · D_ущерб · K_загр · Q", fc=LIGHT, fs=8.3)

    dash = (0, (3, 2))
    poly_arrow(ax, [(19, 54), (23, 54)])
    poly_arrow(ax, [(38, 54), (42, 54)])
    poly_arrow(ax, [(57, 54), (61, 54)])
    poly_arrow(ax, [(81, 54), (86, 54)])
    poly_arrow(ax, [(10.5, 38), (10.5, 49)])
    poly_arrow(ax, [(71, 49), (71, 38)], label="при переполнении", label_pos=(72.0, 44.0))
    ax.texts[-1].set_ha("left")
    poly_arrow(ax, [(101, 48), (101, 39)], label="после выдержки (dwell)", label_pos=(102.0, 43.5))
    ax.texts[-1].set_ha("left")
    poly_arrow(ax, [(81, 33.5), (86, 33.5)])
    poly_arrow(ax, [(101, 29), (101, 19)])
    poly_arrow(ax, [(86, 14), (78, 14)])
    poly_arrow(ax, [(49.5, 49), (49.5, 38)], label="запрос погрузчика", label_pos=(50.5, 43.5), ls=dash, fs=7.2)
    ax.texts[-1].set_ha("left")
    poly_arrow(ax, [(35, 29), (35, 19)], label="загрузка погрузчиков", label_pos=(36.0, 24.0), ls=dash, fs=7.2)
    ax.texts[-1].set_ha("left")
    poly_arrow(ax, [(54, 14), (42, 14)], label="метрики", label_pos=(48.0, 15.4), ls=dash, fs=7.2)
    ax.text(116, 3.2, "Сплошные стрелки — материальные потоки; штриховые — информационные связи",
            ha="right", fontsize=7.6, color=GRAY)
    save(fig, "fig_structure.png")


def flowchart_main():
    fig, ax = new_canvas(8.4, 13.0, (-2, 124), (-37, 146))
    ax.text(61, 142.5, "Блок-схема алгоритма имитационного моделирования", ha="center", fontsize=12.5, fontweight="bold")

    cx = 58
    box(ax, 34, 131, 48, 8, "Начало: загрузка конфигурации,\nсоздание зон, ресурсов и seed", fc=LIGHT, fs=8.7)
    box(ax, 32, 116, 52, 9, "Генерация момента прибытия машины\n(экспоненциальное распределение, λ_вх)", fs=8.5)
    box(ax, 32, 101, 52, 9, "Ожидание свободного дока приёмки\n(ресурс на 3 дока)", fs=8.5)
    box(ax, 32, 86, 52, 9, "Разгрузка очередной паллеты\n(экспоненциальное время, t_разгр)", fs=8.5)
    diamond(ax, cx, 74, 44, 14, "Стейдинг\nзаполнен?", fs=8.5)
    box(ax, 30, 53, 56, 9, "Помещение паллеты в стейджинг\n(с ожиданием при заполнении)", fs=8.5)
    box(ax, 30, 38, 56, 10, "Запрос погрузчика. Выбор целевой зоны\nпо выбранной политике маршрутизации", fs=8.4)
    diamond(ax, cx, 22.5, 52, 14, "Допустимая зона\nили буфер свободны?", fs=8.3)
    box(ax, 30, 1, 56, 8, "Резервирование ёмкости, перемещение\n(треугольное время, t_пер)", fs=8.5)
    box(ax, 26, -11, 64, 8, "Фиксация размещения, ущерба и метрик;\nпланирование отгрузки (dwell)", fs=8.4)
    diamond(ax, cx, -24, 34, 12, "t < T_sim?", fs=8.6)
    box(ax, 88, -30, 33, 12, "Завершение при t = T_sim:\nрасчёт T_цикл, D_ущерб,\nK_загр, Q, баланс потоков", fc=LIGHT, fs=8.0)

    poly_arrow(ax, [(cx, 131), (cx, 125)])
    poly_arrow(ax, [(cx, 116), (cx, 110)])
    poly_arrow(ax, [(cx, 101), (cx, 95)])
    poly_arrow(ax, [(cx, 86), (cx, 81)])
    poly_arrow(ax, [(cx, 67), (cx, 62)], label="нет", label_pos=(61.5, 64.5))
    poly_arrow(ax, [(80, 74), (93, 74), (93, 57.5), (86, 57.5)], label="да: ожидание", label_pos=(86.5, 76.2), fs=7.2)
    poly_arrow(ax, [(cx, 53), (cx, 48)])
    poly_arrow(ax, [(cx, 38), (cx, 29.5)])
    poly_arrow(ax, [(cx, 15.5), (cx, 9)], label="да", label_pos=(61.5, 12.2))
    poly_arrow(ax, [(32, 22.5), (16, 22.5), (16, 43), (30, 43)], label="нет: ожидание 1 с\nи повторная проверка",
               label_pos=(17.2, 31.8), fs=7.2)
    ax.texts[-1].set_ha("left")
    poly_arrow(ax, [(cx, 1), (cx, -3)])
    poly_arrow(ax, [(cx, -11), (cx, -18)])
    poly_arrow(ax, [(41, -24), (12, -24), (12, 120.5), (32, 120.5)], label="да: следующее событие", label_pos=(8.0, 60.0), fs=7.2)
    ax.texts[-1].set_rotation(90)
    poly_arrow(ax, [(75, -24), (88, -24)], label="нет", label_pos=(81.5, -21.5), fs=7.5)
    save(fig, "fig_flowchart_main.png")


def flowchart_routing():
    fig, ax = new_canvas(13.0, 6.6, (0, 122), (0, 64))
    ax.text(61, 61.5, "Блок-схема алгоритма маршрутизации паллеты", ha="center", fontsize=12.5, fontweight="bold")
    box(ax, 41, 53, 40, 7, "Вход: класс паллеты, загрузка и ёмкости зон", fs=9)

    cols = [20, 60, 100]
    lefts = [2, 42, 82]
    box(ax, 2, 39, 36, 9, "Baseline: первая свободная подзона\nв фиксированном порядке", fs=8.6)
    box(ax, 42, 39, 36, 9, "Zonal: основная подзона класса\nпри переполнении — буфер", fs=8.6)
    box(ax, 82, 39, 36, 9, "Adaptive: допустимые подзоны,\nоценка S = r + w · load / cap", fs=8.5)

    diamond(ax, 20, 27, 34, 12, "Свободная подзона\nнайдена?", fs=8.3)
    diamond(ax, 60, 27, 34, 12, "Основная зона\nсвободна?", fs=8.3)
    diamond(ax, 100, 27, 34, 12, "Есть допустимая\nзона с ёмкостью?", fs=8.0)

    box(ax, 4, 4, 16, 8, "Выбрать зону", fs=8.5)
    box(ax, 22, 4, 14, 8, "Буфер", fs=8.5)
    box(ax, 44, 4, 16, 8, "Выбрать зону", fs=8.5)
    box(ax, 62, 4, 14, 8, "Буфер", fs=8.5)
    box(ax, 84, 4, 16, 8, "Зона с минимумом\nоценки", fs=7.6)
    box(ax, 102, 4, 14, 8, "Буфер", fs=8.5)

    poly_arrow(ax, [(61, 53), (61, 50.5)])
    ax.plot([20, 100], [50.5, 50.5], color=BLACK, linewidth=1.1)
    for cx in cols:
        poly_arrow(ax, [(cx, 50.5), (cx, 48)])

    for cx, left in zip(cols, lefts):
        poly_arrow(ax, [(cx, 39), (cx, 33)])
        poly_arrow(ax, [(cx, 21), (cx, 17)])
        ax.plot([left + 8, left + 26], [17, 17], color=BLACK, linewidth=1.1)
        poly_arrow(ax, [(left + 8, 17), (left + 8, 12)])
        poly_arrow(ax, [(left + 26, 17), (left + 26, 12)])
        ax.text(left + 8, 18.3, "да", ha="center", va="center", fontsize=7, color=BLACK,
                bbox=dict(facecolor=WHITE, edgecolor="none", pad=0.5))
        ax.text(left + 26, 18.3, "нет", ha="center", va="center", fontsize=7, color=BLACK,
                bbox=dict(facecolor=WHITE, edgecolor="none", pad=0.5))

    ax.text(61, 0.8, "Примечание: если буфер заполнен, паллета ожидает освобождения места с повторной проверкой через 1 с.",
            ha="center", fontsize=8, color=BLACK)
    save(fig, "fig_flowchart_routing.png")


def uml_classes():
    fig, ax = new_canvas(12.9, 7.6, (0, 136), (-7, 78))
    ax.text(68, 75.5, "UML-диаграмма классов имитационной модели", ha="center", fontsize=13, fontweight="bold")

    def uml_box(x, y, w, h, title, lines, fs=7.4):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="square,pad=0.12", facecolor=WHITE, edgecolor=BLACK, linewidth=1.1))
        header_h = 3.6
        ax.plot([x, x + w], [y + h - header_h, y + h - header_h], color=BLACK, linewidth=1.0)
        ax.text(x + w / 2, y + h - header_h / 2, title, ha="center", va="center", fontsize=fs + 0.6, fontweight="bold")
        ax.text(x + 1.0, y + h - header_h - 1.1, "\n".join(lines), ha="left", va="top", fontsize=fs, linespacing=1.16)

    uml_box(3, 49, 37, 25, "Pallet (паллета)", [
        "id: int",
        "storage_class: str",
        "category: str",
        "fragile, hazardous, oversized: bool",
        "temp_req: str",
        "priority: int",
        "shelf_life_days: int",
        "arrival_time: float",
        "damage_u: float; place_time: float | None",
        "damaged: bool",
    ])
    uml_box(48, 52, 32, 21, "StorageZone (зона)", [
        "name: str",
        "capacity: int",
        "kind: str (storage / buffer)",
        "load: int",
        "+ free: int",
        "+ is_full: bool",
        "+ load_ratio() -> float",
    ])
    uml_box(92, 52, 40, 18, "Truck / Forklift", [
        "Truck: id, arrival_time, pallet_count",
        "Forklift: id",
        "SimPy Resource / Container",
        "Truck — заявка, Forklift — ресурс",
    ])
    uml_box(3, 2, 37, 36, "WarehouseSimulation", [
        "config: dict",
        "env: simpy.Environment",
        "zones: dict[str, StorageZone]",
        "policy: RoutingPolicy",
        "generator: PalletGenerator",
        "collector: MetricsCollector",
        "docks: Resource",
        "forklifts: Resource",
        "shipping_docks: Resource",
        "staging, packing: Container",
        "+ run() -> SimulationResult",
        "- _arrivals()",
        "- _unload_truck()",
        "- _dispatch_pallet()",
        "- _ship_pallet()",
    ])
    uml_box(48, 10, 32, 26, "RoutingPolicy", [
        "name: str",
        "+ choose(pallet, zones)",
        "",
        "Наследники:",
        "BaselineRouting",
        "ZonalRouting",
        "AdaptiveRouting",
        "",
        "build_policy(name, config)",
    ])
    uml_box(92, 8, 40, 28, "MetricsCollector", [
        "generated: int",
        "placed: int",
        "placements: list",
        "shipments: list",
        "forklift_intervals: list",
        "+ record_generation()",
        "+ record_placement(...)",
        "+ add_forklift_interval(...)",
        "+ summarize(T_sim, T_warmup)",
        "  -> dict метрик",
    ])

    poly_arrow(ax, [(21.5, 38), (21.5, 49)])
    ax.text(22.3, 43.5, "агрегирует", fontsize=7.2, ha="left", va="center",
            bbox=dict(facecolor=WHITE, edgecolor="none", pad=0.6))
    poly_arrow(ax, [(40, 62), (48, 62)])
    ax.text(44, 63.6, "хранится", fontsize=6.8, ha="center", va="center",
            bbox=dict(facecolor=WHITE, edgecolor="none", pad=0.3))
    poly_arrow(ax, [(80, 62), (92, 62)])
    ax.text(86, 63.7, "обслуживает", fontsize=6.3, ha="center", va="center",
            bbox=dict(facecolor=WHITE, edgecolor="none", pad=0.3))
    poly_arrow(ax, [(40, 28), (48, 28)])
    ax.text(44, 29.6, "использует", fontsize=6.6, ha="center", va="center",
            bbox=dict(facecolor=WHITE, edgecolor="none", pad=0.3))
    poly_arrow(ax, [(21.5, 2), (21.5, -3.5), (112, -3.5), (112, 8)])
    ax.text(65, -5.7, "собирает метрики", fontsize=7.2, ha="center", va="center")
    save(fig, "fig_uml_classes.png")


def uml_states():
    fig, ax = new_canvas(13.2, 5.5, (0, 152), (0, 62))
    ax.text(76, 59.5, "UML-диаграмма состояний жизненного цикла паллеты", ha="center", fontsize=13, fontweight="bold")

    box(ax, 2, 39, 14, 11, "Ожидание\nдока", fs=8.0)
    box(ax, 20, 39, 13, 11, "Разгрузка", fs=8.0)
    box(ax, 37, 39, 13, 11, "Стейдинг", fs=8.0)
    box(ax, 54, 39, 22, 11, "Маршрутизация\nи ожидание\nпогрузчика", fs=7.8)
    box(ax, 80, 39, 14, 11, "Перемещение", fs=8.0)
    box(ax, 104, 43, 22, 10, "Хранение\nв подзоне", fs=8.0)
    box(ax, 104, 25, 22, 9, "Буфер", fs=8.0)
    box(ax, 128, 26, 22, 11, "Ожидание\nотгрузки (dwell)", fs=7.8)
    box(ax, 128, 7, 22, 10, "Комплектация\nи упаковка", fs=7.8)
    box(ax, 94, 7, 24, 10, "Отгрузка", fs=8.0)

    poly_arrow(ax, [(16, 44.5), (20, 44.5)])
    poly_arrow(ax, [(33, 44.5), (37, 44.5)])
    poly_arrow(ax, [(50, 44.5), (54, 44.5)])
    poly_arrow(ax, [(76, 44.5), (80, 44.5)])

    poly_arrow(ax, [(94, 44.5), (98.5, 44.5), (98.5, 48), (104, 48)], label="есть место", label_pos=(97.5, 50.8), fs=6.8)
    poly_arrow(ax, [(98.5, 44.5), (98.5, 29.5), (104, 29.5)], label="нет места", label_pos=(97.5, 24.2), fs=6.8)
    poly_arrow(ax, [(126, 48), (139, 48), (139, 37)])
    poly_arrow(ax, [(126, 29.5), (128, 29.5)])
    poly_arrow(ax, [(139, 26), (139, 17)])
    poly_arrow(ax, [(128, 12), (118, 12)])
    ax.text(76, 2.0, "При размещении в несовместимой подзоне фиксируется инцидент ущерба (damaged = true)",
            ha="center", fontsize=8, color=BLACK)
    save(fig, "fig_uml_states.png")


def uml_sequence():
    fig, ax = new_canvas(13.2, 8.0, (0, 150), (0, 95))
    ax.text(75, 92, "UML-диаграмма последовательностей обработки паллеты", ha="center", fontsize=13, fontweight="bold")
    lifelines = [
        ("Генератор /\nмашина", 10),
        ("Док\nприёмки", 30),
        ("Стейдинг", 50),
        ("Маршрутизация", 70),
        ("Погрузчик", 90),
        ("Зона /\nбуфер", 110),
        ("Метрики\nи отгрузка", 132),
    ]
    for name, x in lifelines:
        box(ax, x - 8.5, 80, 17, 7, name, fc=LIGHT, fs=7.4)
        ax.plot([x, x], [8, 80], color=BLACK, linestyle=(0, (3, 2)), linewidth=0.8)

    messages = [
        (10, 30, 73, "1. Прибытие машины (Пуассон)"),
        (30, 50, 67, "2. Разгрузка паллеты, помещение в стейджинг"),
        (50, 70, 61, "3. Передача паллеты на маршрутизацию"),
        (70, 90, 55, "4. Запрос погрузчика, выбор зоны или буфера"),
        (90, 110, 49, "5. Перемещение и размещение паллеты"),
        (110, 132, 43, "6. Событие размещения, ущерба и dwell"),
        (132, 110, 37, "7. Запрос отгрузки паллеты"),
        (110, 90, 31, "8. Запрос погрузчика на отгрузку"),
        (90, 132, 25, "9. Перемещение в комплектацию, упаковку"),
    ]
    for x1, x2, y, text in messages:
        direction = 1 if x2 > x1 else -1
        poly_arrow(ax, [(x1, y), (x2, y)])
        ax.text((x1 + x2) / 2, y + 2.2, text, ha="center", va="center", fontsize=7.3, color=BLACK,
                bbox=dict(facecolor=WHITE, edgecolor="none", pad=0.8))

    ax.plot([132, 141, 141], [19, 19, 14], color=BLACK, linewidth=1.0)
    ax.add_patch(FancyArrowPatch((141, 14), (132, 14), arrowstyle="-|>", mutation_scale=9, linewidth=1.0, color=BLACK))
    ax.text(130, 16.5, "10. Упаковка, отгрузка,\nзапись метрик", ha="right", va="center", fontsize=7.2, color=BLACK,
            bbox=dict(facecolor=WHITE, edgecolor="none", pad=0.8))
    ax.text(75, 3.0, "Пунктирные линии — линии жизни участников; стрелки — сообщения",
            ha="center", fontsize=7.8, color=GRAY)
    save(fig, "fig_uml_sequence.png")


DATA_MODEL = {
    "ML_модель": (["Код_модели"], ["Название_модели", "Тип_модели", "Целевая_метрика_модели", "Гиперпараметры_модели"]),
    "Сессия_обучения": (
        ["Код_сессии", "Код_склада (FK)", "Код_администратора (FK)", "Код_модели (FK)"],
        ["Объём_данных_для_сессии", "Дата_начала_сессии", "Время_начала_сессии",
         "Дата_окончания_сессии", "Время_окончания_сессии", "Статус_сессии"],
    ),
    "Версия_модели": (
        ["Код_версии", "Код_администратора (FK)", "Код_сессии (FK)", "Код_склада (FK)", "Код_модели (FK)"],
        ["Номер_версии_модели", "Дата_создания_версии", "Время_создания_версии",
         "Путь_к_весам_версии_модели", "Статус_версии"],
    ),
    "Решение_по_версии": (
        ["Код_решения", "Код_администратора (FK)", "Код_версии (FK)", "Код_сессии (FK)",
         "Код_склада (FK)", "Код_модели (FK)"],
        ["Дата_решения", "Время_решения", "Решение_по_версии", "Комментарий_решения"],
    ),
    "Метрика_модели": (
        ["Код_метрики", "Код_версии (FK)", "Код_администратора (FK)", "Код_сессии (FK)",
         "Код_склада (FK)", "Код_модели (FK)", "Код_решения (FK)"],
        ["Название_метрики", "Значение_метрики", "Дата_замера_метрики", "Время_замера_метрики"],
    ),
    "Администратор_системы": (
        ["Код_администратора"],
        ["Фамилия_администратора", "Имя_администратора", "Отчество_администратора",
         "Роль_администратора", "Логин_администратора"],
    ),
    "Доступ_администратора_к_складу": (
        ["Код_доступа", "Код_склада (FK)", "Код_администратора (FK)"],
        ["Роль_доступа", "Дата_начала_доступа", "Время_начала_доступа",
         "Дата_окончания_доступа", "Время_окончания_доступа", "Статус_доступа"],
    ),
    "Склад": (
        ["Код_склада"],
        ["Название_склада", "Адрес_склада", "Высота_потолков_склада", "Количество_ворот_склада",
         "Температурный_режим_склада", "Статус_склада", "Длина_склада", "Ширина_склада"],
    ),
    "Зона": (
        ["Код_зоны", "Код_склада (FK)"],
        ["Название_зоны", "Тип_зоны_склада", "Максимальная_вместимость_зоны",
         "Текущая_заполненность_зоны", "Интенсивность_движения_зоны",
         "Координата_х_зоны", "Координата_у_зоны"],
    ),
    "Оборудование": (
        ["Код_оборудования", "Код_склада (FK)", "Код_администратора (FK)", "Код_зоны (FK)"],
        ["Название_оборудования", "Тип_оборудования", "Грузоподъёмность_оборудования",
         "Максимальная_скорость_оборудования", "Статус_оборудования"],
    ),
    "Настройка_оборудования": (
        ["Код_настройки", "Код_администратора (FK)", "Код_оборудования (FK)",
         "Код_склада (FK)", "Код_зоны (FK)"],
        ["Дата_настройки", "Время_настройки", "Параметр_настройки",
         "Значение_настройки", "Статус_настройки"],
    ),
    "Работа_оборудования": (
        ["Код_работы", "Код_оборудования (FK)", "Код_склада (FK)",
         "Код_администратора (FK)", "Код_зоны (FK)"],
        ["Дата_входа_в_зону_работы", "Время_входа_в_зону_работы",
         "Дата_выхода_из_зоны_работы", "Время_выхода_из_зоны_работы",
         "Описание_выполненной_работы"],
    ),
    "Синхронизация_ЦД": (
        ["Код_синхронизации", "Код_склада (FK)"],
        ["Дата_синхронизации", "Время_синхронизации",
         "Количество_обновлений_синхронизации", "Статус_синхронизации"],
    ),
    "Задача_маршрутизации": (
        ["Код_задачи", "Код_оборудования (FK)", "Код_склада (FK)", "Код_администратора (FK)",
         "Код_зоны (FK)", "Код_версии (FK)", "Код_сессии (FK)", "Код_модели (FK)"],
        ["Приоритет_задачи", "Дата_постановки_задачи", "Время_постановки_задачи",
         "Плановое_время_выполнения_задачи", "Фактическое_время_выполнения_задачи",
         "Статус_задачи"],
    ),
    "Товар": (
        ["Код_товара"],
        ["Артикул_товара", "Наименование_товара", "Категория_товара", "Флаг_хрупкости_товара",
         "Вес_единицы_товара", "Требуемый_температурный_режим_товара", "Длина_товара",
         "Ширина_товара", "Высота_товара", "Дата_начала_срока_годности_товара",
         "Дата_окончания_срока_годности_товара"],
    ),
    "Правила_сортировки": (
        ["Код_правила", "Код_зоны (FK)", "Код_склада (FK)", "Код_товара (FK)"],
        ["Приоритет_правила", "Условие_размещения_правила",
         "Направление_сортировки_правила", "Совместимость_товара_правила"],
    ),
    "Размещение_товара": (
        ["Код_размещения", "Код_зоны (FK)", "Код_склада (FK)", "Код_товара (FK)"],
        ["Тип_операции_размещения", "Количество_единиц_размещения",
         "Дата_размещения", "Время_размещения", "Статус_размещения"],
    ),
    "Датчик_IoT": (
        ["Код_датчика", "Код_зоны (FK)", "Код_склада (FK)"],
        ["MAC_адрес_датчика", "Модель_датчика", "Тип_датчика", "Дата_установки_датчика",
         "Периодичность_опроса_датчика", "Статус_датчика"],
    ),
    "Телеметрия_датчика": (
        ["Код_телеметрии", "Код_датчика (FK)", "Код_зоны (FK)", "Код_склада (FK)"],
        ["Дата_замера_телеметрии", "Время_замера_телеметрии", "Тип_показателя_телеметрии",
         "Значение_телеметрии", "Единица_измерения_телеметрии", "Флаг_аномалии_телеметрии"],
    ),
    "Журнал_системных_событий": (
        ["Код_события_журнала", "Код_склада (FK)", "Код_администратора (FK)",
         "Код_оборудования (FK)", "Код_зоны (FK)"],
        ["Дата_события", "Время_события", "Тип_события", "Описание_события", "Результат_события"],
    ),
    "Событие_оповещения": (
        ["Код_события", "Код_администратора (FK)", "Код_события_журнала (FK)",
         "Код_склада (FK)", "Код_оборудования (FK)", "Код_зоны (FK)"],
        ["Тип_события", "Текст_события", "Дата_события", "Время_события",
         "Статус_обработки_события"],
    ),
}

FK_PARENT = {
    "Код_модели": "ML_модель",
    "Код_версии": "Версия_модели",
    "Код_сессии": "Сессия_обучения",
    "Код_решения": "Решение_по_версии",
    "Код_склада": "Склад",
    "Код_зоны": "Зона",
    "Код_оборудования": "Оборудование",
    "Код_администратора": "Администратор_системы",
    "Код_товара": "Товар",
    "Код_датчика": "Датчик_IoT",
    "Код_события_журнала": "Журнал_системных_событий",
}


def datalogical_model():
    fig = plt.figure(figsize=(16.6 / 2.54, 22.9 / 2.54), dpi=300, facecolor=WHITE)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 16.6)
    ax.set_ylim(0, 22.9)
    ax.axis("off")
    renderer = fig.canvas.get_renderer()

    def text_width(text, fs, weight="normal"):
        t = ax.text(0, 0, text, fontsize=fs, fontweight=weight)
        bb = t.get_window_extent(renderer=renderer)
        t.remove()
        return bb.width / fig.dpi * 2.54

    ax.text(8.30, 22.66, "Даталогическая модель данных цифрового двойника склада",
            ha="center", va="center", fontsize=9.2, fontweight="bold")

    columns = [
        ["Администратор_системы", "Доступ_администратора_к_складу", "ML_модель",
         "Сессия_обучения", "Версия_модели", "Решение_по_версии"],
        ["Склад", "Зона", "Оборудование", "Настройка_оборудования",
         "Работа_оборудования", "Синхронизация_ЦД"],
        ["Метрика_модели", "Задача_маршрутизации", "Товар",
         "Правила_сортировки", "Размещение_товара"],
        ["Датчик_IoT", "Телеметрия_датчика", "Журнал_системных_событий",
         "Событие_оповещения"],
    ]
    col_x = [0.14, 4.34, 8.54, 12.74]
    tab_w = 3.64
    top_y = 22.12
    pad_x = 0.09
    pad_v = 0.075
    sep_gap = 0.085
    gap_y = 0.55
    base_fs = 5.5
    title_fs = 5.85
    inner_w = tab_w - 2 * pad_x

    boxes = {}
    for ci, names in enumerate(columns):
        y_cursor = top_y
        x = col_x[ci]
        for name in names:
            keys, attrs = DATA_MODEL[name]
            all_fields = [(keys[0], True)] + [(f, False) for f in keys[1:]] + [(f, False) for f in attrs]
            max_w = max(text_width(f, base_fs) for f, _ in all_fields)
            fs = min(base_fs, base_fs * inner_w / max_w)
            tw = text_width(name, title_fs, "bold")
            tfs = min(title_fs, title_fs * inner_w / tw)
            line_h = 0.245
            n = len(all_fields)
            h = 2 * pad_v + sep_gap + n * line_h
            box_top = y_cursor - 0.33
            box_bottom = box_top - h
            ax.text(x + 0.01, y_cursor - 0.015, name, ha="left", va="top",
                    fontsize=tfs, fontweight="bold", zorder=20)
            patch = FancyBboxPatch(
                (x, box_bottom), tab_w, h,
                boxstyle="round,pad=0,rounding_size=0.075",
                linewidth=0.65, edgecolor=BLACK, facecolor=WHITE, zorder=10,
            )
            ax.add_patch(patch)
            y_line = box_bottom + h - pad_v
            for i, (field, is_pk) in enumerate(all_fields):
                yc = y_line - (i + 0.5) * line_h
                ax.text(x + pad_x, yc, field, ha="left", va="center",
                        fontsize=fs, fontweight="bold" if is_pk else "normal", zorder=20)
                if i == len(keys) - 1:
                    sep_y = y_line - (i + 1) * line_h - sep_gap / 2
                    ax.plot([x + 0.035, x + tab_w - 0.035], [sep_y, sep_y],
                            color=BLACK, linewidth=0.55, zorder=15)
            boxes[name] = {
                "x": x, "w": tab_w, "bottom": box_bottom, "top": box_top,
                "title_top": y_cursor, "edges": [],
            }
            y_cursor = box_bottom - gap_y

    edges = []
    for child, (keys, attrs) in DATA_MODEL.items():
        for field in list(keys[1:]) + list(attrs):
            if field.endswith("(FK)"):
                base = field.replace(" (FK)", "")
                parent = FK_PARENT[base]
                edges.append((parent, child))
    edges = sorted(set(edges), key=lambda e: (e[0], e[1]))
    for parent, child in edges:
        boxes[parent]["edges"].append(("out", child))
        boxes[child]["edges"].append(("in", parent))

    # Routing grid
    step = 0.05
    nx, ny = 332, 458
    gx = 0.025 + np.arange(nx) * step
    gy = 0.025 + np.arange(ny) * step
    blocked = np.zeros((ny, nx), dtype=bool)
    inflate = 0.03
    for b in boxes.values():
        x0, x1 = b["x"] - inflate, b["x"] + b["w"] + inflate
        y0, y1 = b["bottom"] - inflate, b["title_top"] + 0.035
        ix = (gx >= x0) & (gx <= x1)
        iy = (gy >= y0) & (gy <= y1)
        blocked[np.ix_(iy, ix)] = True
    # keep title and legend areas free of connector lines
    blocked[gy >= 22.40, :] = True
    blocked[gy <= 2.12, :] = True
    blocked[:, gx <= 0.02] = True
    blocked[:, gx >= 16.58] = True

    def ports_for(b):
        result = []
        off = 0.11
        y0, y1 = b["bottom"], b["top"]
        h = y1 - y0
        for frac in (0.10, 0.28, 0.46, 0.64, 0.82):
            y = y0 + frac * h
            result.append(((b["x"], y), (b["x"] - off, y)))
            result.append(((b["x"] + b["w"], y), (b["x"] + b["w"] + off, y)))
        for frac in (0.22, 0.50, 0.78):
            x = b["x"] + frac * b["w"]
            result.append(((x, y0), (x, y0 - off)))
        snapped = {}
        for boundary, outer in result:
            ix = int(round((outer[0] - 0.025) / step))
            iy = int(round((outer[1] - 0.025) / step))
            if 0 <= ix < nx and 0 <= iy < ny and not blocked[iy, ix]:
                snapped.setdefault((ix, iy), (boundary, outer))
        return snapped

    table_ports = {name: ports_for(b) for name, b in boxes.items()}

    dirs = [(1, 0), (-1, 0), (0, 1), (0, -1)]
    edge_used = {}
    node_used = np.zeros((ny, nx), dtype=np.int16)

    def find_path(src, dst, net_edges):
        src_ports = table_ports[src]
        dst_ports = table_ports[dst]
        dist = {}
        prev = {}
        heap = []
        for (ix, iy), _ in src_ports.items():
            for d, (dx, dy) in enumerate(dirs):
                jx, jy = ix + dx, iy + dy
                if 0 <= jx < nx and 0 <= jy < ny and not blocked[jy, jx]:
                    e = ((ix, iy), (jx, jy))
                    reuse = e in net_edges
                    cost = 0.05 + (0.0 if reuse else 70.0 * edge_used.get(e, 0) + 3.0 * node_used[jy, jx])
                    state = (d, jx, jy)
                    if cost < dist.get(state, 1e18):
                        dist[state] = cost
                        prev[state] = (None, (ix, iy))
                        heapq.heappush(heap, (cost, d, jx, jy))
        target_nodes = set(dst_ports)
        best_goal = None
        while heap:
            cost, d, ix, iy = heapq.heappop(heap)
            state = (d, ix, iy)
            if cost > dist.get(state, 1e18) + 1e-9:
                continue
            if (ix, iy) in target_nodes:
                best_goal = state
                break
            for nd, (dx, dy) in enumerate(dirs):
                jx, jy = ix + dx, iy + dy
                if not (0 <= jx < nx and 0 <= jy < ny) or blocked[jy, jx]:
                    continue
                e = ((ix, iy), (jx, jy))
                if e in net_edges:
                    step_cost = 0.05
                else:
                    step_cost = 1.0
                    if nd != d:
                        step_cost += 2.5
                    step_cost += 80.0 * edge_used.get(e, 0)
                    step_cost += 3.5 * node_used[jy, jx]
                ncost = cost + step_cost
                nstate = (nd, jx, jy)
                if ncost < dist.get(nstate, 1e18):
                    dist[nstate] = ncost
                    prev[nstate] = (state, None)
                    heapq.heappush(heap, (ncost, nd, jx, jy))
        if best_goal is None:
            return None
        nodes_rev = []
        cur = best_goal
        while True:
            nodes_rev.append((cur[1], cur[2]))
            pstate, snode = prev[cur]
            if snode is not None:
                nodes_rev.append(snode)
                break
            cur = pstate
        nodes = list(reversed(nodes_rev))
        sp = src_ports[nodes[0]]
        tp = dst_ports[nodes[-1]]
        return sp[0], sp[1], nodes, tp[1], tp[0]

    routed = []
    failures = 0

    def box_dist(a, b):
        dx = max(0, a["x"] - (b["x"] + b["w"]), b["x"] - (a["x"] + a["w"]))
        dy = max(0, a["bottom"] - b["title_top"], b["bottom"] - a["title_top"])
        return dx + dy

    by_parent = {}
    for parent, child in edges:
        by_parent.setdefault(parent, []).append(child)
    parent_order = sorted(by_parent, key=lambda p: (-len(by_parent[p]), p))
    for parent in parent_order:
        children = sorted(by_parent[parent], key=lambda c: box_dist(boxes[parent], boxes[c]))
        net_edges = set()
        for child in children:
            res = find_path(parent, child, net_edges)
            if res is None:
                failures += 1
                print("route failed", parent, "->", child)
                continue
            b0, o0, nodes, o1, b1 = res
            for (ix, iy), (jx, jy) in zip(nodes, nodes[1:]):
                e = ((ix, iy), (jx, jy))
                net_edges.add(e)
                net_edges.add(((jx, jy), (ix, iy)))
                if edge_used.get(e, 0) == 0:
                    edge_used[e] = 1
                    edge_used[((jx, jy), (ix, iy))] = 1
            for ix, iy in nodes:
                node_used[iy, ix] = min(2, node_used[iy, ix] + 1)
            pts = [b0, (gx[nodes[0][0]], gy[nodes[0][1]])]
            pts += [(gx[ix], gy[iy]) for ix, iy in nodes[1:]]
            pts += [(gx[nodes[-1][0]], gy[nodes[-1][1]]), b1]
            simp = [pts[0]]
            for p in pts[1:]:
                if abs(p[0] - simp[-1][0]) < 1e-6 and abs(p[1] - simp[-1][1]) < 1e-6:
                    continue
                if len(simp) >= 2:
                    ax0, ay0 = simp[-2]
                    ax1, ay1 = simp[-1]
                    if (abs(ax0 - ax1) < 1e-6 and abs(ax1 - p[0]) < 1e-6) or (abs(ay0 - ay1) < 1e-6 and abs(ay1 - p[1]) < 1e-6):
                        simp[-1] = p
                        continue
                simp.append(p)
            routed.append((parent, child, simp))

    crossings = 0
    overlaps = 0
    pair_edges = []
    for i, (_, _, p) in enumerate(routed):
        for a, b in zip(p, p[1:]):
            pair_edges.append((i, a, b))
    for i in range(len(pair_edges)):
        ii, a, b = pair_edges[i]
        for j in range(i + 1, len(pair_edges)):
            jj, c, d = pair_edges[j]
            if ii == jj:
                continue
            # axis-aligned segment intersection check
            ah = abs(a[1] - b[1]) < 1e-6
            ch = abs(c[1] - d[1]) < 1e-6
            if ah == ch:
                continue
            if ah:
                x1, x2 = sorted((a[0], b[0]))
                y = a[1]
                yy1, yy2 = sorted((c[1], d[1]))
                x = c[0]
                if x1 - 1e-6 <= x <= x2 + 1e-6 and yy1 - 1e-6 <= y <= yy2 + 1e-6:
                    crossings += 1
            else:
                y1, y2 = sorted((a[1], b[1]))
                x = a[0]
                xx1, xx2 = sorted((c[0], d[0]))
                y = c[1]
                if xx1 - 1e-6 <= x <= xx2 + 1e-6 and y1 - 1e-6 <= y <= y2 + 1e-6:
                    crossings += 1
    for i, (src, dst, pts) in enumerate(routed):
        ax.plot([p[0] for p in pts], [p[1] for p in pts], color=BLACK, linewidth=0.50,
                solid_capstyle="round", solid_joinstyle="round", zorder=3)
        ax.add_patch(Circle((pts[-1][0], pts[-1][1]), radius=0.050, facecolor=BLACK,
                            edgecolor=BLACK, linewidth=0.2, zorder=14))
    print(f"datamodel: {len(routed)} links, {failures} failures, {crossings} crossings")

    # legend in the free lower zone
    lx = 0.22
    ly = 1.80
    ax.text(lx, ly, "Условные обозначения:", fontsize=5.9, fontweight="bold", ha="left", va="top")
    ax.text(lx, ly - 0.30, "PK — первичный ключ (выделен полужирным);  FK — внешний ключ;",
            fontsize=5.5, ha="left", va="top")
    ax.text(lx, ly - 0.57, "● — сторона «многие» связи «один ко многим» (1:M).",
            fontsize=5.5, ha="left", va="top")
    ax.text(lx + 11.4, ly - 0.30, "Линии соединяют сущности по внешним ключам.",
            fontsize=5.5, ha="left", va="top")
    ax.text(lx + 11.4, ly - 0.57, "Все имена атрибутов уникальны в пределах модели.",
            fontsize=5.5, ha="left", va="top")
    save(fig, "fig_datalogical.png")


def main():
    setup()
    structure_scheme()
    flowchart_main()
    flowchart_routing()
    uml_classes()
    uml_states()
    uml_sequence()
    datalogical_model()
    print("diagrams saved to", FIGURES)


if __name__ == "__main__":
    main()
