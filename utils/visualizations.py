"""
visualizations.py — Chart generation using Matplotlib & Seaborn.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
from config import CHART_STYLE, CHART_DPI, QUANTITATIVE_COLOR, QUALITATIVE_COLOR, PALETTE, MAX_PIE_CATEGORIES

# ── Shared theme ──────────────────────────────────────────────────────────────
BG = "#0F1117"
FG = "#FAFAFA"
GRID = "#2A2D3E"
ACCENT = QUANTITATIVE_COLOR


def _base_fig(w=8, h=4.5):
    fig, ax = plt.subplots(figsize=(w, h), facecolor=BG)
    ax.set_facecolor(BG)
    ax.tick_params(colors=FG, labelsize=10)
    for spine in ax.spines.values():
        spine.set_edgecolor(GRID)
    ax.xaxis.label.set_color(FG)
    ax.yaxis.label.set_color(FG)
    ax.title.set_color(FG)
    ax.grid(color=GRID, linestyle="--", linewidth=0.6, alpha=0.7)
    return fig, ax


# ── Quantitative ──────────────────────────────────────────────────────────────

def plot_histogram(series: pd.Series, title: str) -> plt.Figure:
    s = series.dropna()
    fig, ax = _base_fig()
    n_bins = min(40, max(10, int(np.sqrt(len(s)))))
    ax.hist(s, bins=n_bins, color=QUANTITATIVE_COLOR, edgecolor=BG, linewidth=0.5, alpha=0.85)
    # KDE overlay
    s_sorted = np.sort(s.values)
    from scipy.stats import gaussian_kde  # optional soft dep — graceful fail
    try:
        kde = gaussian_kde(s_sorted)
        ax2 = ax.twinx()
        ax2.set_facecolor(BG)
        ax2.plot(s_sorted, kde(s_sorted), color="#FF6584", linewidth=2, label="KDE")
        ax2.set_ylabel("Density", color=FG, fontsize=10)
        ax2.tick_params(colors=FG)
        ax2.yaxis.label.set_color(FG)
        for spine in ax2.spines.values():
            spine.set_edgecolor(GRID)
    except Exception:
        pass
    ax.set_xlabel(title, fontsize=11)
    ax.set_ylabel("Frequency", fontsize=11)
    ax.set_title(f"Histogram — {title}", fontsize=13, fontweight="bold", pad=12)
    fig.tight_layout()
    return fig


def plot_boxplot(series: pd.Series, title: str) -> plt.Figure:
    s = series.dropna()
    fig, ax = _base_fig(w=6, h=4)
    bp = ax.boxplot(
        s,
        vert=True,
        patch_artist=True,
        widths=0.4,
        boxprops=dict(facecolor=QUANTITATIVE_COLOR, color=FG, alpha=0.7),
        medianprops=dict(color="#FF6584", linewidth=2.5),
        whiskerprops=dict(color=FG, linewidth=1.5),
        capprops=dict(color=FG, linewidth=2),
        flierprops=dict(marker="o", color="#FF6584", markersize=5, alpha=0.7),
    )
    ax.set_xticklabels([title])
    ax.set_ylabel("Value", fontsize=11)
    ax.set_title(f"Boxplot — {title}", fontsize=13, fontweight="bold", pad=12)
    fig.tight_layout()
    return fig


# ── Qualitative ───────────────────────────────────────────────────────────────

def plot_bar(series: pd.Series, title: str, top_n: int = 15) -> plt.Figure:
    s = series.dropna().astype(str)
    counts = s.value_counts().head(top_n)
    fig, ax = _base_fig(w=9, h=5)
    palette = sns.color_palette("cool", len(counts))
    bars = ax.barh(counts.index[::-1], counts.values[::-1], color=palette[::-1], edgecolor=BG, linewidth=0.4)
    # Value labels
    for bar, val in zip(bars, counts.values[::-1]):
        ax.text(val + max(counts.values) * 0.01, bar.get_y() + bar.get_height() / 2,
                str(val), va="center", ha="left", color=FG, fontsize=9)
    ax.set_xlabel("Count", fontsize=11)
    ax.set_title(f"Bar Chart — {title}", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlim(0, max(counts.values) * 1.15)
    fig.tight_layout()
    return fig


def plot_pie(series: pd.Series, title: str, max_cat: int = MAX_PIE_CATEGORIES) -> plt.Figure:
    s = series.dropna().astype(str)
    counts = s.value_counts()
    if len(counts) > max_cat:
        counts = counts.head(max_cat)

    palette = sns.color_palette("cool", len(counts))
    fig, ax = plt.subplots(figsize=(7, 5), facecolor=BG)
    wedges, texts, autotexts = ax.pie(
        counts.values,
        labels=counts.index,
        autopct="%1.1f%%",
        startangle=140,
        colors=palette,
        pctdistance=0.78,
        wedgeprops=dict(edgecolor=BG, linewidth=1.5),
    )
    for t in texts:
        t.set_color(FG)
        t.set_fontsize(9)
    for at in autotexts:
        at.set_color(BG)
        at.set_fontweight("bold")
        at.set_fontsize(8)
    ax.set_title(f"Pie Chart — {title}", fontsize=13, fontweight="bold", color=FG, pad=14)
    fig.tight_layout()
    return fig
