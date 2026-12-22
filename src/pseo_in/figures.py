"""Static figures (PNG). Colors: a fixed categorical order, validated for colorblind separation."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"]
TEXT = "#191919"
TEXT_2 = "#666666"
GRID = "#e6e6e6"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.edgecolor": GRID,
    "axes.labelcolor": TEXT_2,
    "axes.titlecolor": TEXT,
    "axes.titlesize": 12,
    "axes.titleweight": "bold",
    "axes.titlelocation": "left",
    "xtick.color": TEXT_2,
    "ytick.color": TEXT,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.facecolor": "white",
    "savefig.facecolor": "white",
    "savefig.dpi": 200,
})

dollars = FuncFormatter(lambda x, _: f"${x/1000:,.0f}k")
pct = FuncFormatter(lambda x, _: f"{x:+.0f}%")
SOURCE = "Source: U.S. Census Bureau, Post-Secondary Employment Outcomes (PSEO), Indiana. 2023 dollars."


def _finish(fig, path: Path, note: str = SOURCE):
    fig.text(0.01, -0.03, note, fontsize=8, color=TEXT_2, ha="left", va="bottom")
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)


def earnings_ladder(summary: pd.DataFrame, path: Path):
    s = summary.sort_values("typical_median_y5")
    y = np.arange(len(s))
    fig, ax = plt.subplots(figsize=(8, 7.5))
    ax.hlines(y, s["typical_median_y1"], s["typical_median_y5"], color=GRID, lw=2, zorder=1)
    ax.scatter(s["typical_median_y1"], y, s=46, color=SERIES[0], edgecolor="white", lw=2,
               zorder=2, label="1 year after graduation")
    ax.scatter(s["typical_median_y5"], y, s=46, color=SERIES[1], edgecolor="white", lw=2,
               zorder=3, label="5 years after graduation")
    ax.set_yticks(y, s["field"])
    ax.xaxis.set_major_formatter(dollars)
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)
    top = s.iloc[-1]
    ax.annotate("Year 1", (top.typical_median_y1, len(s) - 1), xytext=(0, 9),
                textcoords="offset points", ha="center", fontsize=9, color=TEXT)
    ax.annotate("Year 5", (top.typical_median_y5, len(s) - 1), xytext=(0, 9),
                textcoords="offset points", ha="center", fontsize=9, color=TEXT)
    ax.set_title("Typical median earnings of bachelor's graduates, by field")
    ax.set_xlabel("Median annual earnings (graduate-weighted across colleges)")
    ax.legend(loc="lower right", frameon=False)
    _finish(fig, path)


def premium_plot(table: pd.DataFrame, path: Path, base_label: str):
    t = table.sort_values("within_coef")
    y = np.arange(len(t))
    fig, ax = plt.subplots(figsize=(8, 7.5))
    for k, (coef, se, color, label, off) in enumerate([
        ("raw_coef", "raw_se", SERIES[0], "All colleges pooled", 0.17),
        ("within_coef", "within_se", SERIES[1], "Within the same college", -0.17),
    ]):
        mid = 100 * (np.exp(t[coef]) - 1)
        lo = 100 * (np.exp(t[coef] - 1.96 * t[se]) - 1)
        hi = 100 * (np.exp(t[coef] + 1.96 * t[se]) - 1)
        ax.hlines(y + off, lo, hi, color=color, lw=2, alpha=0.55)
        ax.scatter(mid, y + off, s=40, color=color, edgecolor="white", lw=2, zorder=3, label=label)
    ax.axvline(0, color=TEXT_2, lw=1)
    ax.set_yticks(y, t["field"])
    ax.xaxis.set_major_formatter(pct)
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)
    ax.set_title(f"Year-5 earnings gap vs. {base_label} majors")
    ax.set_xlabel("Difference in median earnings (95% CI, SEs clustered by college)")
    ax.legend(loc="lower right", frameon=False)
    _finish(fig, path)


def growth_plot(table: pd.DataFrame, path: Path, base_label: str, base_growth: float):
    t = table.sort_values("coef")
    y = np.arange(len(t))
    fig, ax = plt.subplots(figsize=(8, 7))
    vals = 100 * t["coef"]
    ax.barh(y, vals, height=0.62, color=SERIES[0])
    ax.errorbar(vals, y, xerr=1.96 * 100 * t["se"], fmt="none", ecolor=TEXT_2, lw=1, capsize=0)
    ax.axvline(0, color=TEXT_2, lw=1)
    ax.set_yticks(y, t["field"])
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:+.0f}"))
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)
    ax.set_title(f"Earnings growth, year 1 to year 5, vs. {base_label} majors")
    ax.set_xlabel(f"Difference in log-point growth x100, within college "
                  f"(base: {100 * base_growth:.0f} log points)")
    _finish(fig, path)


def cohort_trend(trend: pd.DataFrame, fields: list[str], path: Path):
    fig, ax = plt.subplots(figsize=(8, 5))
    last_y = []
    for color, code in zip(SERIES, fields):
        g = trend[trend.cipcode == code].dropna(subset=["y1_p50_earnings"])
        ax.plot(g["cohort_start"], g["y1_p50_earnings"], color=color, lw=2,
                marker="o", ms=5, mec="white", mew=1.5)
        last_y.append((g["y1_p50_earnings"].iloc[-1], g["field"].iloc[0], g["cohort_start"].iloc[-1]))
    # direct labels at line ends, nudged apart
    last_y.sort()
    placed = []
    for val, label, x in last_y:
        yv = val
        while placed and yv - placed[-1] < 2300:
            yv = placed[-1] + 2300
        placed.append(yv)
        ax.annotate(label, (x, val), xytext=(x + 0.6, yv), textcoords="data",
                    va="center", fontsize=9, color=TEXT)
    cohorts = sorted(trend["cohort_start"].unique())
    labels = trend.drop_duplicates("cohort_start").set_index("cohort_start")["cohort_label"]
    ax.set_xticks(cohorts, [labels[c] for c in cohorts], rotation=0, fontsize=8)
    ax.set_xlim(min(cohorts) - 0.5, max(cohorts) + 7.5)
    ax.yaxis.set_major_formatter(dollars)
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.set_title("Year-1 median earnings by graduation cohort, Indiana bachelor's")
    ax.set_xlabel("Graduation cohort (3-year groups)")
    _finish(fig, path)
