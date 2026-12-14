from pathlib import Path

import pandas as pd
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "data" / "results"
FIGURES = ROOT / "data" / "figures"
OUTPUT = ROOT / "docs" / "Презентация_Курсовая_ИМДП.pptx"

DARK = RGBColor(20, 45, 90)
ACCENT = RGBColor(31, 119, 180)
GRAY = RGBColor(70, 70, 70)


def fmt(value, digits=2):
    return f"{float(value):.{digits}f}".replace(".", ",")


def add_title(slide, text):
    bar = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(1.0))
    bar.fill.solid()
    bar.fill.fore_color.rgb = DARK
    bar.line.fill.background()
    box = slide.shapes.add_textbox(Inches(0.45), Inches(0.16), Inches(12.4), Inches(0.7))
    frame = box.text_frame
    frame.word_wrap = True
    p = frame.paragraphs[0]
    p.text = text
    p.font.size = Pt(26)
    p.font.bold = True
    p.font.color.rgb = RGBColor(255, 255, 255)
    p.font.name = "Calibri"


def add_bullets(slide, items, left=0.7, top=1.35, width=12.0, height=5.6, size=20):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    frame = box.text_frame
    frame.word_wrap = True
    first = True
    for item in items:
        p = frame.paragraphs[0] if first else frame.add_paragraph()
        first = False
        p.text = "• " + item
        p.space_after = Pt(10)
        p.font.size = Pt(size)
        p.font.color.rgb = GRAY
        p.font.name = "Calibri"


def add_image(slide, name, left, top, width=None, height=None):
    path = FIGURES / name
    if width is not None:
        slide.shapes.add_picture(str(path), Inches(left), Inches(top), width=Inches(width))
    else:
        slide.shapes.add_picture(str(path), Inches(left), Inches(top), height=Inches(height))


def add_table(slide, headers, rows, left, top, width, height, font_size=14):
    shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(left), Inches(top), Inches(width), Inches(height))
    table = shape.table
    for col, header in enumerate(headers):
        cell = table.cell(0, col)
        cell.text = header
        for paragraph in cell.text_frame.paragraphs:
            paragraph.alignment = PP_ALIGN.CENTER
            for run in paragraph.runs:
                run.font.size = Pt(font_size)
                run.font.bold = True
                run.font.color.rgb = RGBColor(255, 255, 255)
        cell.fill.solid()
        cell.fill.fore_color.rgb = DARK
    for row_index, row in enumerate(rows, 1):
        for col, value in enumerate(row):
            cell = table.cell(row_index, col)
            cell.text = str(value)
            for paragraph in cell.text_frame.paragraphs:
                paragraph.alignment = PP_ALIGN.CENTER if col > 0 else PP_ALIGN.LEFT
                for run in paragraph.runs:
                    run.font.size = Pt(font_size)
                    run.font.color.rgb = GRAY
            cell.fill.solid()
            cell.fill.fore_color.rgb = RGBColor(240, 244, 250) if row_index % 2 == 0 else RGBColor(255, 255, 255)


def main():
    task1 = pd.read_csv(RESULTS / "task1_summary.csv")
    task2 = pd.read_csv(RESULTS / "task2_grid.csv")
    validation = pd.read_csv(RESULTS / "validation_erlang.csv").iloc[0]
    normal = task2[task2["within_norm"]]

    def t1(scenario, policy, column):
        return task1[(task1["scenario"] == scenario) & (task1["policy"] == policy)].iloc[0][column]

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    slide = prs.slides.add_slide(blank)
    bg = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = DARK
    bg.line.fill.background()
    box = slide.shapes.add_textbox(Inches(0.8), Inches(1.7), Inches(11.7), Inches(2.6))
    frame = box.text_frame
    frame.word_wrap = True
    p = frame.paragraphs[0]
    p.text = "Имитационное моделирование складского комплекса с дифференцированными зонами хранения и сравнением алгоритмов маршрутизации"
    p.font.size = Pt(32)
    p.font.bold = True
    p.font.color.rgb = RGBColor(255, 255, 255)
    sub = slide.shapes.add_textbox(Inches(0.8), Inches(4.8), Inches(11.7), Inches(1.5))
    tf = sub.text_frame
    tf.word_wrap = True
    for index, line in enumerate([
        "Курсовая работа по дисциплине «Имитационное моделирование дискретных процессов»",
        "Студент группы ИУ5-72Б: Э. Кудабаева",
        "Руководитель: М.В. Чёрненький",
        "2026 г.",
    ]):
        para = tf.paragraphs[0] if index == 0 else tf.add_paragraph()
        para.text = line
        para.font.size = Pt(18 if index == 0 else 16)
        para.font.color.rgb = RGBColor(220, 230, 245)

    slide = prs.slides.add_slide(blank)
    add_title(slide, "Актуальность и проблема")
    add_bullets(slide, [
        "Склад работает с разнородными грузами: хрупкие, охлаждённые, опасные, крупногабаритные, обычные.",
        "Жёсткие правила WMS не учитывают загрузку зон, число свободных погрузчиков и пиковые колебания потока.",
        "При переполнении подзон возникают очереди, задержки, переполнение буфера и повреждение товаров.",
        "Проверка конфигурации на реальном складе дорога и рискованна — необходима имитационная модель.",
        "Аналитические модели не описывают дифференцированные зоны, буфер, конкуренцию ресурсов и переходные режимы.",
    ], top=1.45, size=21)

    slide = prs.slides.add_slide(blank)
    add_title(slide, "Цель и задачи работы")
    add_bullets(slide, [
        "Цель — разработать дискретно-событийную имитационную модель склада с дифференцированными зонами хранения и сравнить алгоритмы маршрутизации.",
        "Задача 1: сравнить Baseline, Zonal и Adaptive в штатном и пиковом режимах (30 прогонов Монте-Карло).",
        "Задача 2: параметрическое исследование N_погр × p_хруп × λ (75 точек, 30 прогонов на точку).",
        "Проверить достоверность модели по формуле Эрланга B и балансу потоков.",
        "Сформировать рекомендации по конфигурации ресурсов склада.",
    ], top=1.45, size=20)

    slide = prs.slides.add_slide(blank)
    add_title(slide, "Объект моделирования и параметры")
    add_bullets(slide, [
        "Один складской комплекс: приёмка (3 дока), стейджинг (30), 5 подзон хранения, буфер (40), комплектация (20), отгрузка (2 дока).",
        "Подзоны: ambient 120, fragile 45, chilled 55, hazardous 25, oversized 25 паллет.",
        "Вход: λ = 3–5 машин/ч (Пуассон), N_пал ~ N(20, 5), p_хруп = 0,10–0,30, p_холод = 0,15, p_опасн = 0,05, p_крупн = 0,10.",
        "Обслуживание: разгрузка Exp(1,0 мин), перемещение Triangular(0,8; 1,5; 2,5) мин, 2–6 погрузчиков.",
        "Моделирование: 8 ч смены, warm-up 1 ч, 30 прогонов на точку.",
    ], top=1.35, width=12.2, height=5.7, size=19)

    slide = prs.slides.add_slide(blank)
    add_title(slide, "Структурная схема имитационной модели")
    add_image(slide, "fig_structure.png", 0.55, 1.15, width=12.2)

    slide = prs.slides.add_slide(blank)
    add_title(slide, "Алгоритмы маршрутизации")
    add_bullets(slide, [
        "Baseline: первая свободная подзона в фиксированном порядке [ambient, fragile, chilled, hazardous, oversized], при переполнении — буфер.",
        "Zonal: основная подзона класса груза; при переполнении — буфер.",
        "Adaptive: допустимые подзоны класса; оценка S = риск ущерба + 0,05 × загрузка; при отсутствии свободных — буфер.",
        "Риск ущерба задан матрицей 5×6: правильная подзона 0,2 %, резервная для хрупких 12 %, грубые нарушения 30–60 %.",
        "Метрики: T_цикл, D_ущерб, K_загр, Q, доля буфера, индекс ущерба по классам.",
    ], top=1.45, size=20)

    slide = prs.slides.add_slide(blank)
    add_title(slide, "Планирование экспериментов")
    add_bullets(slide, [
        "Задача 1 — сравнение политик:",
        "  • штатный режим: λ = 4, N_погр = 5, p_хруп = 0,20;",
        "  • пиковый режим: λ = 5, N_погр = 4, p_хруп = 0,30;",
        "  • по 30 независимых прогонов, 95 % доверительные интервалы.",
        "Задача 2 — сетка: N_погр ∈ {2,3,4,5,6}, p_хруп ∈ {0,10…0,30}, λ ∈ {3,4,5}; 75 точек × 30 прогонов = 2250 прогонов.",
        "Критерии нормы: T_цикл ≤ 30 мин, D_ущерб ≤ 1 %, K_загр = 0,75–0,85, Q ≥ 40 паллет/ч.",
    ], top=1.35, size=19)

    slide = prs.slides.add_slide(blank)
    add_title(slide, "Проверка достоверности модели")
    add_image(slide, "fig_validation_erlang.png", 0.7, 1.25, width=6.8)
    add_bullets(slide, [
        "M/G/K/K: K = 4 канала, A = 3,2 Эрл, 100 000 заявок.",
        f"Аналитика: B = {fmt(validation['analytic_blocking'], 4)}.",
        f"Имитация: B = {fmt(validation['simulated_blocking'], 4)}.",
        f"Отклонение: {fmt(validation['relative_error_pct'], 2)} % (допуск 5 %).",
        "Дополнительно: баланс потоков, детерминизм по seed, 19 тестов pytest.",
    ], left=7.8, top=1.6, width=5.1, height=5.2, size=19)

    slide = prs.slides.add_slide(blank)
    add_title(slide, "Задача 1: результаты сравнения политик")
    rows = []
    for policy in ("baseline", "zonal", "adaptive"):
        rows.append([
            policy,
            fmt(t1("nominal", policy, "t_cycle_mean_min_mean"), 1),
            fmt(t1("nominal", policy, "damage_rate_mean") * 100, 2),
            fmt(t1("nominal", policy, "k_load_mean"), 3),
            fmt(t1("nominal", policy, "throughput_mean"), 1),
        ])
    add_table(slide, ["Политика", "T_цикл, мин", "D_ущерб, %", "K_загр", "Q, паллет/ч"], rows, 0.7, 1.3, 6.2, 2.6, 14)
    add_image(slide, "fig_task1_damage.png", 7.1, 1.25, width=5.7)
    add_bullets(slide, [
        f"Штатный режим: Zonal {fmt(t1('nominal','zonal','damage_rate_mean')*100,2)} % и Adaptive {fmt(t1('nominal','adaptive','damage_rate_mean')*100,2)} % против Baseline {fmt(t1('nominal','baseline','damage_rate_mean')*100,2)} %.",
        f"Пиковый режим: время цикла ≈ {fmt(t1('peak','adaptive','t_cycle_mean_min_mean'),1)} мин, K_загр ≈ {fmt(t1('peak','adaptive','k_load_mean'),2)} — перегрузка.",
        f"Adaptive снижает долю буфера с {fmt(t1('peak','zonal','buffer_share_mean')*100,2)} % (Zonal) до {fmt(t1('peak','adaptive','buffer_share_mean')*100,2)} % при ущербе {fmt(t1('peak','adaptive','damage_rate_mean')*100,2)} %.",
    ], left=0.7, top=4.2, width=12.0, height=2.7, size=17)

    slide = prs.slides.add_slide(blank)
    add_title(slide, "Задача 1: буфер и индекс ущерба по классам")
    add_image(slide, "fig_task1_buffer_share.png", 0.6, 1.2, width=6.1)
    add_image(slide, "fig_task1_damage_by_class.png", 6.8, 1.2, width=6.0)
    add_bullets(slide, [
        "Baseline повреждает 34–59 % охлаждённых, опасных и крупногабаритных грузов.",
        "Zonal и Adaptive удерживают ущерб в пределах 1 % в обоих режимах.",
        "В пике Adaptive использует резервную подзону вместо буфера, снижая максимальную загрузку буфера с 19,3 до 1,9 паллеты.",
    ], top=5.2, width=12.2, height=1.9, size=16)

    slide = prs.slides.add_slide(blank)
    add_title(slide, "Задача 2: область нормативной работы")
    add_image(slide, "fig_task2_t_cycle_lambda4.png", 0.55, 1.2, width=5.8)
    add_bullets(slide, [
        f"Из 75 комбинаций нормативны {len(normal)}:",
        "  • λ = 4 маш./ч: 5 погрузчиков при p_хруп = 0,10…0,30;",
        "  • λ = 5 маш./ч: 6 погрузчиков при p_хруп ≤ 0,25;",
        "  • λ = 3 маш./ч: нормативный диапазон K_загр не достигается (0,867 при 3; 0,729 при 4);",
        "  • λ = 5, p_хруп = 0,30, N = 6: D_ущерб = 1,05 % — требуется расширение fragile-зоны.",
    ], left=6.8, top=1.4, width=6.0, height=5.4, size=18)

    slide = prs.slides.add_slide(blank)
    add_title(slide, "Выводы и рекомендации")
    add_bullets(slide, [
        "Baseline недопустим для разнородных грузов: доля ущерба 16,45–16,99 %.",
        "Zonal минимизирует ущерб (0,14–0,16 %), но в пике перегружает буфер (5,17 % паллет).",
        "Adaptive обеспечивает компромисс: ущерб 0,21–0,72 %, буфер 0,36–0,67 %.",
        "Для λ = 4 рекомендуется 5 погрузчиков; для λ = 5 — 6 погрузчиков и p_хруп ≤ 0,25.",
        "Достоверность подтверждена: отклонение от Эрланга B 0,16 %, 19 тестов, воспроизводимость по seed.",
        "Развитие в ВКР: обучаемая маршрутизация, расширение классов грузов, интерфейс и 3D-визуализация.",
    ], top=1.4, size=19)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    prs.save(OUTPUT)
    print(OUTPUT)


if __name__ == "__main__":
    main()
