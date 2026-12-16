"""Charts: production over time and seasonal maximum."""
from pathlib import Path

import matplotlib.pyplot as plt

from analyze import load_silver, seasonal_stats

FIGURES = Path("figures")
PLOTS = [
    ("pv_w", "PV production", "#f39c12"),
    ("wind_w", "Wind production", "#3498db"),
    ("total_w", "Total production", "#2ecc71"),
]
ORDER = {"Winter": 0, "Spring": 1, "Summer": 2, "Autumn": 3}


def time_series(df):
    fig, axes = plt.subplots(3, 1, figsize=(14, 10), sharex=True)
    for ax, (column, title, color) in zip(axes, PLOTS):
        ax.plot(df["timestamp"], df[column] / 1e6, color=color, linewidth=0.6)
        ax.set(title=title, ylabel="Power (MW)")
        ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIGURES / "time_series.png", dpi=150)
    plt.close(fig)


def seasonal_maximum(df):
    fig, axes = plt.subplots(3, 1, figsize=(14, 12))
    for ax, (column, title, color) in zip(axes, PLOTS):
        stats = seasonal_stats(df, column)
        stats = stats.sort_values(["year", "season"], key=lambda s: s.replace(ORDER)
                                  if s.name == "season" else s)
        labels = stats["year"].astype(str) + " " + stats["season"]
        ax.bar(labels, stats["max_mw"], color=color)
        ax.set(title=f"{title}: seasonal maximum", ylabel="Power (MW)")
        ax.tick_params(axis="x", rotation=45)
        ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIGURES / "seasonal_maximum.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    FIGURES.mkdir(exist_ok=True)
    data = load_silver()
    time_series(data)
    seasonal_maximum(data)
    print(f"Charts saved in {FIGURES}/")
