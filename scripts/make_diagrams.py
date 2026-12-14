from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Polygon

ROOT = Path(__file__).resolve().parents[1]
FIGURES = ROOT / "data" / "figures"


def setup():
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})
    FIGURES.mkdir(parents=True, exist_ok=True)


def box(ax, x, y, w, h, text, fc="#e8f0fb", ec="#2f4b7c", fs=9, bold=False):
    patch = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.25,rounding_size=0.6",
        linewidth=1.1,
        edgecolor=ec,
        facecolor=fc,
    )
    ax.add_patch(patch)
    ax.text(
        x + w / 2,
        y + h / 2,
        text,
        ha="center",
        va="center",
        fontsize=fs,
        fontweight="bold" if bold else "normal",
        wrap=True,
    )
    return (x, y, w, h)


def diamond(ax, x, y, w, h, text, fc="#fff2cc", ec="#7f6000", fs=8.5):
    points = [
        (x + w / 2, y + h),
        (x + w, y + h / 2),
        (x + w / 2, y),
        (x, y + h / 2),
    ]
    ax.add_patch(Polygon(points, closed=True, facecolor=fc, edgecolor=ec, linewidth=1.1))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs)


def arrow(ax, start, end, text=None, style="-|>", ls="-", color="#333333", fs=8, rad=0.0, offset=(0, 0)):
    ax.add_patch(
        FancyArrowPatch(
            start,
            end,
            arrowstyle=style,
            mutation_scale=11,
            linewidth=1.1,
            linestyle=ls,
            color=color,
            connectionstyle=f"arc3,rad={rad}",
        )
    )
    if text:
        mx = (start[0] + end[0]) / 2 + offset[0]
        my = (start[1] + end[1]) / 2 + offset[1]
        ax.text(mx, my, text, ha="center", va="center", fontsize=fs, color="#333333")


def new_canvas(w, h, xlim, ylim):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.axis("off")
    return fig, ax


def save(fig, name):
    fig.savefig(FIGURES / name, dpi=170, bbox_inches="tight")
    plt.close(fig)


def structure_scheme():
    fig, ax = new_canvas(13, 6.8, (0, 120), (0, 66))
    ax.text(60, 63, "Структурная схема имитационной модели склада", ha="center", fontsize=13, fontweight="bold")

    box(ax, 3, 44, 18, 9, "Входящий поток\n(Пуассон, λ = 3–5 маш./ч)", fc="#e2f0d9", ec="#548235")
    box(ax, 26, 44, 16, 9, "Приёмка\n3 дока, разгрузка", fc="#ddebf7")
    box(ax, 47, 44, 16, 9, "Стейдинг\n(30 паллет)", fc="#ddebf7")
    box(ax, 68, 44, 17, 9, "Блок маршрутизации\nBaseline / Zonal / Adaptive", fc="#fff2cc", ec="#7f6000")
    box(ax, 90, 42, 26, 14, "Подзоны хранения\nambient 120 · fragile 45\nchilled 55 · hazardous 25\noversized 25", fc="#fce4d6", ec="#c55a11")
    box(ax, 90, 24, 26, 9, "Буфер\n40 паллет", fc="#f8cbad", ec="#c55a11")

    arrow(ax, (21, 48.5), (26, 48.5))
    arrow(ax, (42, 48.5), (47, 48.5))
    arrow(ax, (63, 48.5), (68, 48.5))
    arrow(ax, (85, 49.5), (90, 49.5))
    arrow(ax, (76, 44), (98, 33), text="при переполнении", ls="--", offset=(3, 2))

    box(ax, 90, 5, 26, 9, "Комплектация и упаковка\n(20 паллет)", fc="#ddebf7")
    box(ax, 55, 5, 23, 9, "Отгрузка\n2 дока", fc="#ddebf7")
    box(ax, 22, 5, 22, 9, "Выходной поток\n(отгруженные паллеты)", fc="#e2f0d9", ec="#548235")
    arrow(ax, (103, 24), (103, 14))
    arrow(ax, (90, 9.5), (78, 9.5))
    arrow(ax, (55, 9.5), (44, 9.5))
    ax.text(70, 17.5, "паллеты из зон и буфера\nпосле выдержки (dwell)", ha="center", fontsize=8, color="#444444")

    box(ax, 3, 24, 24, 9, "Погрузчики (2–6)\nобщий ресурс перемещений", fc="#e1d5e7", ec="#7030a0")
    box(ax, 46, 24, 24, 9, "Сбор метрик\nT_цикл · D_ущерб · K_загр · Q", fc="#ededed", ec="#595959")
    box(ax, 3, 5, 13, 9, "Генератор\nатрибутов паллет", fc="#ededed", ec="#595959")
    arrow(ax, (15, 30), (31, 46.5), ls="--", color="#7030a0", text="перемещения", offset=(-4, 2))
    arrow(ax, (95, 24), (95, 14), ls="--")
    for start in [(76, 40), (103, 42), (70, 42), (60, 30), (15, 14)]:
        arrow(ax, start, (58, 30), ls=":", color="#777777")
    ax.text(63, 37, "события и показатели", fontsize=7.5, color="#555555", ha="center")
    save(fig, "fig_structure.png")


def flowchart_main():
    fig, ax = new_canvas(9.2, 12.8, (0, 100), (-3, 138))
    ax.text(50, 135, "Блок-схема алгоритма имитационного моделирования", ha="center", fontsize=12.5, fontweight="bold")
    box(ax, 32, 124, 36, 7, "Начало: загрузка конфигурации,\nсоздание зон, ресурсов и seed", fc="#e2f0d9", ec="#548235")
    box(ax, 30, 111, 40, 7, "Генерация момента прибытия машины\n(экспоненциальное распределение, λ)", fc="#ddebf7")
    box(ax, 30, 98, 40, 7, "Ожидание свободного дока приёмки\n(ресурс на 3 дока)", fc="#ddebf7")
    box(ax, 30, 85, 40, 7, "Разгрузка очередной паллеты\n(экспоненциальное время)", fc="#ddebf7")
    diamond(ax, 28, 66, 44, 13, "Стейдинг заполнен?", fs=8)
    box(ax, 31, 53, 38, 7, "Поместить паллету в стейдинг\n(ожидание при заполнении)", fc="#ddebf7")
    box(ax, 28, 39, 44, 8, "Запрос погрузчика. Выбор зоны\nпо выбранной политике маршрутизации", fc="#fff2cc", ec="#7f6000")
    diamond(ax, 28, 21, 44, 13, "Допустимая зона\nили буфер свободны?", fs=7.8)
    box(ax, 31, 9, 38, 7, "Резервирование ёмкости,\nперемещение (треугольное время)", fc="#ddebf7")
    box(ax, 31, 0, 38, 6, "Фиксация размещения, ущерба и метрик,\nпланирование отгрузки (dwell)", fc="#e1d5e7", ec="#7030a0")

    arrow(ax, (50, 124), (50, 118))
    arrow(ax, (50, 111), (50, 105))
    arrow(ax, (50, 98), (50, 92))
    arrow(ax, (50, 85), (50, 79))
    arrow(ax, (50, 66), (50, 60), text="нет", offset=(4, 0))
    arrow(ax, (72, 72.5), (80, 72.5), style="-", color="#333333")
    ax.text(83, 74, "да", fontsize=8)
    arrow(ax, (80, 72.5), (80, 56.5), style="-", color="#333333")
    arrow(ax, (80, 56.5), (69, 56.5), text="ожидание", offset=(0, 2))
    arrow(ax, (50, 53), (50, 47))
    arrow(ax, (50, 39), (50, 34))
    arrow(ax, (50, 21), (50, 16), text="да", offset=(4, 0))
    arrow(ax, (28, 27.5), (12, 27.5), style="-", color="#333333")
    arrow(ax, (12, 27.5), (12, 44), style="-", color="#333333")
    arrow(ax, (12, 44), (28, 44), color="#333333")
    ax.text(13, 21, "нет: ожидание 1 с\nи повторная проверка", fontsize=7.2, ha="left", color="#333333")
    arrow(ax, (50, 9), (50, 6))

    box(ax, 76, 3.5, 22, 12, "Завершение при t = T_sim:\nрасчёт T_цикл, D_ущерб,\nK_загр, Q, доли буфера,\nпроверка баланса потоков", fc="#ededed", ec="#595959", fs=6.8)
    arrow(ax, (69, 3), (76, 9), style="-|>", color="#333333", ls="--")
    ax.text(71.5, 5.5, "конец\nимитации", fontsize=6.5, ha="center")

    box(ax, 3, 76, 19, 22, "Параллельно:\nотгрузка паллет\nиз зон и буфера\n\nзапрос погрузчика →\nкомплектация →\nдоки отгрузки", fc="#f2f2f2", ec="#7f7f7f", fs=7.5)
    arrow(ax, (22, 87), (30, 90), ls="--", color="#777777")
    save(fig, "fig_flowchart_main.png")


def flowchart_routing():
    fig, ax = new_canvas(13, 6.2, (0, 130), (0, 62))
    ax.text(65, 59, "Блок-схема алгоритма маршрутизации паллеты", ha="center", fontsize=12.5, fontweight="bold")
    box(ax, 45, 47, 40, 7, "Вход: класс паллеты, загрузка и ёмкости зон", fc="#e2f0d9", ec="#548235")

    box(ax, 2, 34, 38, 6, "Baseline: первая свободная зона\nв фиксированном порядке", fc="#fce4d6", ec="#c55a11", fs=8)
    box(ax, 46, 34, 38, 6, "Zonal: основная зона класса\n(приоритетная подзона)", fc="#ddebf7", fs=8)
    box(ax, 90, 34, 38, 6, "Adaptive: допустимые зоны класса,\nоценка = риск + w·загрузка", fc="#e1d5e7", ec="#7030a0", fs=8)
    arrow(ax, (55, 47), (21, 40))
    arrow(ax, (65, 47), (65, 40))
    arrow(ax, (75, 47), (109, 40))

    diamond(ax, 4, 18, 34, 11, "Свободная зона\nнайдена?", fs=8)
    diamond(ax, 48, 18, 34, 11, "Основная зона\nсвободна?", fs=8)
    diamond(ax, 92, 18, 34, 11, "Есть свободная\nдопустимая зона?", fs=7.6)
    arrow(ax, (21, 34), (21, 29))
    arrow(ax, (65, 34), (65, 29))
    arrow(ax, (109, 34), (109, 29))

    box(ax, 2, 5, 18, 6, "Выбрать зону", fc="#d9ead3", ec="#548235", fs=8)
    box(ax, 22, 5, 18, 6, "Буфер", fc="#f8cbad", ec="#c55a11", fs=8)
    arrow(ax, (17, 18), (11, 11), text="да", offset=(-2, 1))
    arrow(ax, (30, 21), (28, 11), text="нет", offset=(2, 1))

    box(ax, 46, 5, 18, 6, "Выбрать зону", fc="#d9ead3", ec="#548235", fs=8)
    box(ax, 66, 5, 18, 6, "Буфер", fc="#f8cbad", ec="#c55a11", fs=8)
    arrow(ax, (58, 18), (55, 11), text="да", offset=(-2, 1))
    arrow(ax, (73, 21), (72, 11), text="нет", offset=(2, 1))

    box(ax, 90, 5, 18, 6, "Зона с минимумом\nоценки", fc="#d9ead3", ec="#548235", fs=7.2)
    box(ax, 110, 5, 18, 6, "Буфер", fc="#f8cbad", ec="#c55a11", fs=8)
    arrow(ax, (103, 18), (99, 11), text="да", offset=(-2, 1))
    arrow(ax, (119, 21), (119, 11), text="нет", offset=(2, 1))

    box(ax, 31, 44, 11, 5, "если буфер занят —\nожидание 1 с", fc="#ededed", ec="#7f7f7f", fs=6.5)
    arrow(ax, (22, 5), (31, 42), ls=":", style="-", color="#777777")
    arrow(ax, (75, 5), (78, 42), ls=":", style="-", color="#777777")
    arrow(ax, (128, 5), (125, 42), ls=":", style="-", color="#777777")
    save(fig, "fig_flowchart_routing.png")


def uml_classes():
    fig, ax = new_canvas(13, 7.4, (0, 130), (0, 74))
    ax.text(65, 71, "UML-диаграмма классов имитационной модели", ha="center", fontsize=13, fontweight="bold")

    def uml_box(x, y, w, h, title, lines):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.15,rounding_size=0.3", facecolor="#ffffff", edgecolor="#333333", linewidth=1.1))
        ax.add_patch(FancyBboxPatch((x, y + h - 3), w, 3, boxstyle="round,pad=0.15,rounding_size=0.3", facecolor="#ddebf7", edgecolor="#333333", linewidth=1.1))
        ax.text(x + w / 2, y + h - 1.5, title, ha="center", va="center", fontweight="bold", fontsize=9)
        ax.text(x + 1, y + h - 4, "\n".join(lines), ha="left", va="top", fontsize=6.8)

    uml_box(4, 44, 34, 21, "Pallet (паллета)", [
        "id: int",
        "storage_class: str",
        "category: str",
        "fragile, hazardous, oversized: bool",
        "temp_req: str",
        "priority: int; shelf_life_days: int",
        "arrival_time: float",
        "damage_u: float",
        "place_time: float | None",
        "damaged: bool",
    ])
    uml_box(46, 50, 34, 15, "StorageZone (зона)", [
        "name: str",
        "capacity: int",
        "kind: str (storage/buffer)",
        "load: int",
        "+ free: int",
        "+ is_full: bool",
        "+ load_ratio() -> float",
    ])
    uml_box(88, 50, 36, 15, "Truck / Forklift", [
        "Truck: id, arrival_time, pallet_count",
        "Forklift: id",
        "Используются как заявки и ресурсы",
        "SimPy Resource / Container",
    ])
    uml_box(4, 12, 34, 23, "WarehouseSimulation", [
        "config: dict",
        "env: simpy.Environment",
        "zones: dict[str, StorageZone]",
        "policy: RoutingPolicy",
        "generator: PalletGenerator",
        "collector: MetricsCollector",
        "docks, forklifts, shipping_docks",
        "staging, packing: Container",
        "+ run() -> SimulationResult",
        "- _arrivals(), _unload_truck()",
        "- _dispatch_pallet(), _ship_pallet()",
    ])
    uml_box(46, 22, 34, 19, "RoutingPolicy", [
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
    uml_box(88, 20, 36, 20, "MetricsCollector", [
        "generated: int; placed: int",
        "placements: list",
        "shipments: list",
        "forklift_intervals: list",
        "+ record_generation()",
        "+ record_placement(...)",
        "+ add_forklift_interval(...)",
        "+ summarize(T_sim, T_warmup)",
        "  -> dict метрик",
    ])
    arrow(ax, (38, 56), (46, 56), text="содержит", fs=7)
    arrow(ax, (80, 56), (88, 56), text="обслуживает", fs=7)
    arrow(ax, (21, 44), (21, 35), style="-|>", text="агрегирует", fs=7, offset=(-4, 0))
    arrow(ax, (46, 27), (38, 27), style="-|>", text="использует", fs=7, offset=(0, 1))
    arrow(ax, (80, 27), (88, 27), style="-|>", text="собирает", fs=7, offset=(0, 1))
    save(fig, "fig_uml_classes.png")


def uml_states():
    fig, ax = new_canvas(13.5, 5.6, (0, 140), (0, 58))
    ax.text(70, 55, "UML-диаграмма состояний жизненного цикла паллеты", ha="center", fontsize=13, fontweight="bold")
    states = [
        (3, 30, "Ожидание\nдока", "#ddebf7"),
        (20, 30, "Разгрузка", "#ddebf7"),
        (36, 30, "Стейдинг", "#ddebf7"),
        (52, 30, "Маршрутизация\nи ожидание\nпогрузчика", "#fff2cc"),
        (72, 30, "Перемещение", "#ddebf7"),
        (89, 39, "Хранение\nв подзоне", "#d9ead3"),
        (89, 17, "Буфер", "#f8cbad"),
        (108, 39, "Ожидание\nотгрузки (dwell)", "#e1d5e7"),
        (108, 17, "Комплектация\nи упаковка", "#ddebf7"),
        (126, 28, "Отгрузка", "#e2f0d9"),
    ]
    for x, y, text, color in states:
        box(ax, x, y, 12, 11 if "\n" in text else 8, text, fc=color, fs=7.5)
    arrow(ax, (15, 34), (20, 34))
    arrow(ax, (32, 34), (36, 34))
    arrow(ax, (48, 34), (52, 34))
    arrow(ax, (64, 34), (72, 34))
    arrow(ax, (84, 37), (89, 43))
    arrow(ax, (84, 32), (89, 23), text="нет места", fs=7, offset=(0, 3))
    arrow(ax, (101, 44), (108, 44), text="dwell", fs=7, offset=(0, 2))
    arrow(ax, (101, 22), (108, 22), text="dwell", fs=7, offset=(0, 2))
    arrow(ax, (120, 42), (126, 35), style="-|>")
    arrow(ax, (120, 22), (128, 28), style="-|>")
    ax.text(79, 7, "Размещение в несовместимой зоне фиксирует событие ущерба (атрибут damaged = true)", ha="center", fontsize=8, color="#a61c00")
    ax.text(70, 1.5, "Параллельно для каждой паллеты планируется отгрузка после выдержки; освобождение зоны происходит после перемещения на комплектацию", ha="center", fontsize=7.2, color="#555555")
    save(fig, "fig_uml_states.png")


def uml_sequence():
    fig, ax = new_canvas(12.5, 8.6, (0, 125), (0, 92))
    ax.text(62.5, 89, "UML-диаграмма последовательностей обработки паллеты", ha="center", fontsize=13, fontweight="bold")
    lifelines = [
        ("Генератор /\nмашина", 8),
        ("Док\nприёмки", 26),
        ("Стейдинг", 44),
        ("Маршрутизация", 64),
        ("Погрузчик", 84),
        ("Зона /\nбуфер", 104),
        ("Метрики\nи отгрузка", 120),
    ]
    for name, x in lifelines:
        box(ax, x - 8, 78, 16, 7, name, fc="#e8f0fb", fs=7.5)
        ax.plot([x, x], [8, 78], color="#777777", linestyle="--", linewidth=0.9)
    messages = [
        (8, 26, 72, "1. Прибытие машины (Пуассон)"),
        (26, 8, 67, "2. Запрос свободного дока"),
        (26, 44, 61, "3. Разгрузка паллеты, помещение в стейдинг"),
        (44, 64, 55, "4. Передача паллеты на маршрутизацию"),
        (64, 64, 50, "5. Выбор целевой зоны или буфера"),
        (64, 84, 45, "6. Запрос погрузчика"),
        (84, 104, 39, "7. Резервирование места, перемещение"),
        (104, 84, 34, "8. Подтверждение размещения"),
        (84, 120, 29, "9. Запись метрик, ущерба, планирование отгрузки"),
        (104, 120, 23, "10. Событие отгрузки после dwell"),
        (120, 120, 18, "11. Комплектация, упаковка, доки отгрузки"),
        (120, 8, 12, "12. Завершение жизненного цикла паллеты"),
    ]
    for x1, x2, y, text in messages:
        if x1 == x2:
            ax.add_patch(FancyArrowPatch((x1, y + 1), (x1 + 7, y + 1), arrowstyle="-", linewidth=1.0, color="#333333"))
            ax.add_patch(FancyArrowPatch((x1 + 7, y - 1), (x1, y - 1), arrowstyle="-|>", mutation_scale=9, linewidth=1.0, color="#333333"))
            ax.text(x1 + 9, y, text, fontsize=7.2, va="center")
        else:
            ax.add_patch(FancyArrowPatch((x1, y), (x2, y), arrowstyle="-|>", mutation_scale=9, linewidth=1.0, color="#333333"))
            ax.text((x1 + x2) / 2 + 1, y + 1.5, text, fontsize=7.2, ha="center")
    save(fig, "fig_uml_sequence.png")


def main():
    setup()
    structure_scheme()
    flowchart_main()
    flowchart_routing()
    uml_classes()
    uml_states()
    uml_sequence()
    print("diagrams saved to", FIGURES)


if __name__ == "__main__":
    main()
