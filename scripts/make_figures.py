import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "data" / "results"
FIGURES = ROOT / "data" / "figures"

POLICIES = ["baseline", "zonal", "adaptive"]
POLICY_LABELS = {
    "baseline": "Baseline",
    "zonal": "Zonal",
    "adaptive": "Adaptive",
}
POLICY_COLORS = {
    "baseline": "#d95f02",
    "zonal": "#1b9e77",
    "adaptive": "#7570b3",
}
SCENARIO_LABELS = {
    "nominal": "Штатный режим",
    "peak": "Пиковый режим",
}
CLASS_LABELS = {
    "ambient": "Обычные",
    "fragile": "Хрупкие",
    "chilled": "Охлаждённые",
    "hazardous": "Опасные",
    "oversized": "Крупногабарит",
}


def setup():
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 10,
            "axes.grid": True,
            "grid.alpha": 0.25,
            "figure.dpi": 150,
            "savefig.dpi": 150,
            "savefig.bbox": "tight",
        }
    )
    FIGURES.mkdir(parents=True, exist_ok=True)


def task1_grouped_bars(
    summary, metric, ylabel, title, filename, scale=1.0, norm_line=None, norm_band=None
):
    scenarios = list(SCENARIO_LABELS.keys())
    fig, ax = plt.subplots(figsize=(8.2, 4.6))
    x = np.arange(len(scenarios))
    width = 0.24
    for index, policy in enumerate(POLICIES):
        subset = summary[summary["policy"] == policy].set_index("scenario")
        means = [subset.loc[s, f"{metric}_mean"] * scale for s in scenarios]
        errors = [subset.loc[s, f"{metric}_ci95"] * scale for s in scenarios]
        positions = x + (index - 1) * width
        ax.bar(
            positions,
            means,
            width=width,
            yerr=errors,
            capsize=4,
            label=POLICY_LABELS[policy],
            color=POLICY_COLORS[policy],
            edgecolor="black",
            linewidth=0.6,
        )
        for pos, value, error in zip(positions, means, errors):
            ax.text(
                pos,
                value + error,
                f"{value:.2f}" if scale != 1.0 or metric == "k_load" else f"{value:.1f}",
                ha="center",
                va="bottom",
                fontsize=8,
                rotation=0,
            )
    ax.set_xticks(x)
    ax.set_xticklabels([SCENARIO_LABELS[s] for s in scenarios])
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    if norm_line is not None:
        ax.axhline(norm_line, color="black", linestyle="--", linewidth=1, label="Норматив")
    if norm_band is not None:
        ax.axhspan(norm_band[0], norm_band[1], color="green", alpha=0.08, label="Нормативный диапазон")
    ax.legend(loc="best", fontsize=8)
    fig.savefig(FIGURES / filename)
    plt.close(fig)


def plot_task1():
    summary = pd.read_csv(RESULTS / "task1_summary.csv")
    task1_grouped_bars(
        summary,
        "t_cycle_mean_min",
        "Среднее время цикла, мин",
        "Среднее время цикла обработки паллеты",
        "fig_task1_t_cycle.png",
        norm_line=30.0,
    )
    task1_grouped_bars(
        summary,
        "damage_rate",
        "Доля повреждённых паллет, %",
        "Доля повреждённых паллет",
        "fig_task1_damage.png",
        scale=100.0,
        norm_line=1.0,
    )
    task1_grouped_bars(
        summary,
        "k_load",
        "Коэффициент загрузки погрузчиков",
        "Загрузка погрузчиков",
        "fig_task1_k_load.png",
        norm_band=(0.75, 0.85),
    )
    task1_grouped_bars(
        summary,
        "throughput",
        "Пропускная способность, паллет/ч",
        "Пропускная способность склада",
        "fig_task1_throughput.png",
        norm_line=40.0,
    )
    task1_grouped_bars(
        summary,
        "buffer_share",
        "Доля паллет в буфере, %",
        "Доля паллет, направленных в буфер",
        "fig_task1_buffer_share.png",
        scale=100.0,
    )

    nominal = summary[summary["scenario"] == "nominal"].set_index("policy")
    classes = list(CLASS_LABELS.keys())
    fig, ax = plt.subplots(figsize=(8.4, 4.6))
    x = np.arange(len(classes))
    width = 0.24
    for index, policy in enumerate(POLICIES):
        values = [
            nominal.loc[policy, f"class_damage_rate_{storage_class}_mean"] * 100.0
            for storage_class in classes
        ]
        positions = x + (index - 1) * width
        ax.bar(
            positions,
            values,
            width=width,
            label=POLICY_LABELS[policy],
            color=POLICY_COLORS[policy],
            edgecolor="black",
            linewidth=0.6,
        )
    ax.set_xticks(x)
    ax.set_xticklabels([CLASS_LABELS[c] for c in classes])
    ax.set_ylabel("Доля повреждённых паллет, %")
    ax.set_title("Индекс ущерба по классам грузов (штатный режим)")
    ax.legend(fontsize=8)
    fig.savefig(FIGURES / "fig_task1_damage_by_class.png")
    plt.close(fig)


def plot_task2():
    grid = pd.read_csv(RESULTS / "task2_grid.csv")
    for rate in sorted(grid["rate_per_hour"].unique()):
        subset = grid[grid["rate_per_hour"] == rate]
        pivot_cycle = subset.pivot(
            index="forklifts", columns="p_fragile", values="t_cycle_mean_min_mean"
        )
        pivot_damage = (
            subset.pivot(index="forklifts", columns="p_fragile", values="damage_rate_mean")
            * 100.0
        )
        fig, ax = plt.subplots(figsize=(6.6, 4.6))
        sns.heatmap(
            pivot_cycle,
            annot=True,
            fmt=".1f",
            cmap="YlOrRd",
            ax=ax,
            cbar_kws={"label": "Время цикла, мин"},
        )
        ax.set_xlabel("Доля хрупких грузов")
        ax.set_ylabel("Число погрузчиков")
        ax.set_title(f"Среднее время цикла (λ = {rate:g} маш./ч)")
        fig.savefig(FIGURES / f"fig_task2_t_cycle_lambda{int(rate)}.png")
        plt.close(fig)

        fig, ax = plt.subplots(figsize=(6.6, 4.6))
        sns.heatmap(
            pivot_damage,
            annot=True,
            fmt=".2f",
            cmap="Reds",
            ax=ax,
            cbar_kws={"label": "Доля ущерба, %"},
        )
        ax.set_xlabel("Доля хрупких грузов")
        ax.set_ylabel("Число погрузчиков")
        ax.set_title(f"Доля повреждённых паллет (λ = {rate:g} маш./ч)")
        fig.savefig(FIGURES / f"fig_task2_damage_lambda{int(rate)}.png")
        plt.close(fig)

    subset = grid[grid["rate_per_hour"] == 4.0]
    fig, ax = plt.subplots(figsize=(7.4, 4.4))
    for p_value in sorted(subset["p_fragile"].unique()):
        part = subset[subset["p_fragile"] == p_value].sort_values("forklifts")
        ax.plot(
            part["forklifts"],
            part["k_load_mean"],
            marker="o",
            label=f"p = {p_value:.2f}",
        )
    ax.axhspan(0.75, 0.85, color="green", alpha=0.1, label="Нормативный диапазон")
    ax.set_xlabel("Число погрузчиков")
    ax.set_ylabel("Коэффициент загрузки")
    ax.set_title("Загрузка погрузчиков при λ = 4 маш./ч")
    ax.legend(fontsize=8)
    ax.set_xticks(sorted(subset["forklifts"].unique()))
    fig.savefig(FIGURES / "fig_task2_k_load.png")
    plt.close(fig)


def plot_validation():
    validation = pd.read_csv(RESULTS / "validation_erlang.csv").iloc[0]
    fig, ax = plt.subplots(figsize=(5.6, 4.2))
    labels = ["Аналитика (Эрланг B)", "Имитация"]
    values = [validation["analytic_blocking"], validation["simulated_blocking"]]
    bars = ax.bar(labels, values, color=["#4c72b0", "#dd8452"], edgecolor="black", linewidth=0.6)
    for bar, value in zip(bars, values):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            value,
            f"{value:.4f}",
            ha="center",
            va="bottom",
        )
    ax.set_ylabel("Вероятность отказа")
    ax.set_title("Проверка модели по формуле Эрланга B (M/G/K/K)")
    ax.set_ylim(0, max(values) * 1.25)
    ax.text(
        0.5,
        0.92,
        f"Относительное отклонение: {validation['relative_error_pct']:.2f}%",
        transform=ax.transAxes,
        ha="center",
    )
    fig.savefig(FIGURES / "fig_validation_erlang.png")
    plt.close(fig)


def main():
    setup()
    plot_task1()
    plot_task2()
    plot_validation()
    print("figures saved to", FIGURES)


if __name__ == "__main__":
    main()
