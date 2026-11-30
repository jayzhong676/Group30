"""Chart builders.

Every function returns a :class:`matplotlib.figure.Figure` (never opens a
window), so the same figure can be embedded in tkinter, saved as PNG or base64
encoded into the HTML report.  matplotlib is optional: when it is missing the
GUI shows a readable hint instead of crashing.
"""

from __future__ import annotations

import io

import pandas as pd

from .analyzer import correlation_table, group_stats, hourly_table, month_pivot, month_table
from .i18n import code_label, t

try:  # pragma: no cover - exercised only when the dependency is present
    import matplotlib

    matplotlib.use("Agg")
    from matplotlib.figure import Figure
    from matplotlib.ticker import MaxNLocator

    HAS_MPL = True
except Exception:  # pragma: no cover - fallback path
    Figure = None  # type: ignore[assignment]
    MaxNLocator = None  # type: ignore[assignment]
    HAS_MPL = False


PALETTE = {
    "accent": "#0F766E",
    "accent_soft": "#14B8A6",
    "blue": "#0284C7",
    "amber": "#F59E0B",
    "red": "#DC2626",
    "violet": "#7C3AED",
    "grid": "#E2E8F0",
    "text": "#1F2933",
    "muted": "#64748B",
    "surface": "#FFFFFF",
}

SERIES_COLORS = [
    PALETTE["accent"], PALETTE["blue"], PALETTE["amber"],
    PALETTE["violet"], PALETTE["red"], PALETTE["accent_soft"],
]

FIG_SIZE = (7.8, 4.3)


def _style() -> None:
    """Apply the shared look once matplotlib is importable."""
    from .i18n import plot_font

    font = plot_font()
    matplotlib.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": [font, "DejaVu Sans"],
        "axes.unicode_minus": False,
        "figure.facecolor": PALETTE["surface"],
        "savefig.facecolor": PALETTE["surface"],
        "axes.facecolor": PALETTE["surface"],
        "axes.edgecolor": "#CBD5E1",
        "axes.labelcolor": PALETTE["text"],
        "axes.titlecolor": PALETTE["text"],
        "axes.titlesize": 12,
        "axes.titleweight": "bold",
        "axes.titlepad": 12,
        "axes.labelsize": 10,
        "text.color": PALETTE["text"],
        "xtick.color": PALETTE["muted"],
        "ytick.color": PALETTE["muted"],
        "xtick.labelsize": 9,
        "ytick.labelsize": 9,
        "grid.color": PALETTE["grid"],
        "grid.linewidth": 0.8,
        "legend.frameon": False,
        "legend.fontsize": 9,
    })


_styled = False


def _figure() -> "Figure":
    global _styled
    if not _styled:
        _style()
        _styled = True
    fig = Figure(figsize=FIG_SIZE, dpi=100)
    ax = fig.add_subplot(111)
    ax.grid(True, axis="y", linestyle="--", alpha=0.7)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    return fig


def _finish(fig: "Figure") -> "Figure":
    fig.tight_layout()
    return fig


def placeholder(message: str) -> "Figure | None":
    """A blank figure carrying a message, used before data is loaded."""
    if not HAS_MPL:
        return None
    fig = _figure()
    ax = fig.axes[0]
    ax.axis("off")
    ax.text(0.5, 0.5, message, ha="center", va="center",
            fontsize=11, color=PALETTE["muted"], wrap=True,
            transform=ax.transAxes)
    return _finish(fig)


# ---------------------------------------------------------------- chart types
def monthly_trend(daily: pd.DataFrame, lang: str | None = None) -> "Figure | None":
    """Line per year: average daily rentals for each month."""
    if not HAS_MPL:
        return None
    fig = _figure()
    ax = fig.axes[0]
    ax.grid(True, axis="y", linestyle="--", alpha=0.7)
    table = month_table(daily)
    if table.empty:
        return placeholder(t("msg_no_data_chart", lang))

    pivot = month_pivot(table)
    pivot = pivot.reindex(range(1, 13))
    for position, year in enumerate(pivot.columns):
        colour = SERIES_COLORS[position % len(SERIES_COLORS)]
        ax.plot(pivot.index, pivot[year], marker="o", markersize=4.5,
                linewidth=2.0, color=colour, label=str(year))
        ax.fill_between(pivot.index, pivot[year].fillna(0), color=colour, alpha=0.08)

    ax.set_title(t("chart_trend", lang))
    ax.set_xlabel(t("axis_month", lang))
    ax.set_ylabel(t("axis_day", lang))
    ax.set_xticks(list(range(1, 13)))
    ax.set_xlim(0.5, 12.5)
    ax.yaxis.set_major_locator(MaxNLocator(nbins=6, integer=True))
    if len(pivot.columns) > 1:
        ax.legend(title=None, loc="upper left")
    return _finish(fig)


def group_bar(stats: pd.DataFrame, lang: str | None = None,
              title_key: str = "chart_weather") -> "Figure | None":
    """Bar chart of mean daily rentals per category, annotated with share."""
    if not HAS_MPL:
        return None
    fig = _figure()
    ax = fig.axes[0]
    ax.grid(True, axis="y", linestyle="--", alpha=0.7)
    if stats is None or stats.empty:
        return placeholder(t("msg_no_data_chart", lang))

    labels = [
        f"{row.group}\n{row.share:.0%}"
        for row in stats.itertuples(index=False)
    ]
    positions = list(range(len(stats)))
    values = stats["mean"].tolist()
    colours = [SERIES_COLORS[i % len(SERIES_COLORS)] for i in positions]
    bars = ax.bar(positions, values, color=colours, width=0.58, alpha=0.92,
                  edgecolor="white", linewidth=0.8)

    top = max(values) if values else 1.0
    for bar, value in zip(bars, values):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + top * 0.02,
                f"{value:,.0f}", ha="center", va="bottom",
                fontsize=9, color=PALETTE["text"], fontweight="bold")

    ax.set_title(t(title_key, lang))
    ax.set_ylabel(t("axis_rentals", lang))
    ax.set_xticks(positions)
    ax.set_xticklabels(labels)
    ax.set_ylim(0, top * 1.18 if top else 1)
    ax.yaxis.set_major_locator(MaxNLocator(nbins=6, integer=True))
    return _finish(fig)


def weather_box(daily: pd.DataFrame, column: str = "weathersit",
                lang: str | None = None) -> "Figure | None":
    """Box plot of daily rentals for each weather situation."""
    if not HAS_MPL:
        return None
    fig = _figure()
    ax = fig.axes[0]
    if daily.empty or column not in daily.columns:
        return placeholder(t("msg_no_data_chart", lang))

    subset = daily[[column, "cnt"]].dropna()
    if subset.empty:
        return placeholder(t("msg_no_data_chart", lang))

    codes = sorted(subset[column].unique())
    data = [subset.loc[subset[column] == code, "cnt"].to_numpy() for code in codes]
    box = ax.boxplot(data, patch_artist=True, widths=0.5,
                     medianprops={"color": "#0F172A", "linewidth": 1.6},
                     whiskerprops={"color": "#94A3B8"},
                     capprops={"color": "#94A3B8"},
                     flierprops={"marker": "o", "markersize": 3,
                                 "markerfacecolor": PALETTE["amber"],
                                 "markeredgecolor": "none", "alpha": 0.6})
    for patch, index in zip(box["boxes"], range(len(data))):
        patch.set_facecolor(SERIES_COLORS[index % len(SERIES_COLORS)])
        patch.set_alpha(0.75)
        patch.set_edgecolor("white")

    ax.set_title(t("chart_box", lang))
    ax.set_ylabel(t("axis_day", lang))
    ax.set_xticks(range(1, len(codes) + 1))
    ax.set_xticklabels([code_label(column, code, lang) for code in codes])
    ax.yaxis.set_major_locator(MaxNLocator(nbins=6, integer=True))
    return _finish(fig)


def correlation_heatmap(corr: pd.DataFrame, lang: str | None = None) -> "Figure | None":
    """Annotated correlation matrix."""
    if not HAS_MPL:
        return None
    fig = _figure()
    ax = fig.axes[0]
    ax.grid(False)
    if corr is None or corr.empty:
        return placeholder(t("msg_no_data_chart", lang))

    matrix = corr.to_numpy(dtype=float)
    image = ax.imshow(matrix, cmap="RdYlBu_r", vmin=-1, vmax=1, aspect="auto")
    labels = list(corr.columns)
    ax.set_xticks(range(len(labels)))
    ax.set_yticks(range(len(labels)))
    ax.set_xticklabels(labels, rotation=30, ha="right")
    ax.set_yticklabels(labels)
    for row in range(len(labels)):
        for col in range(len(labels)):
            value = matrix[row, col]
            colour = "white" if abs(value) > 0.55 else PALETTE["text"]
            ax.text(col, row, f"{value:.2f}", ha="center", va="center",
                    fontsize=9, color=colour)
    ax.set_title(t("chart_corr", lang))
    bar = fig.colorbar(image, ax=ax, fraction=0.046, pad=0.03)
    bar.outline.set_visible(False)
    bar.ax.tick_params(labelsize=8, colors=PALETTE["muted"])
    return _finish(fig)


def hourly_curve(table: pd.DataFrame, lang: str | None = None) -> "Figure | None":
    """Average rentals for each hour of the day."""
    if not HAS_MPL:
        return None
    fig = _figure()
    ax = fig.axes[0]
    if table is None or table.empty:
        return placeholder(t("msg_hourly_unavailable", lang))

    ax.plot(table["hour"], table["mean"], color=PALETTE["accent"],
            linewidth=2.2, marker="o", markersize=3.5)
    ax.fill_between(table["hour"], table["mean"], color=PALETTE["accent"], alpha=0.12)
    peak = table.loc[table["mean"].idxmax()]
    ax.annotate(
        f"{peak['mean']:,.0f}",
        xy=(peak["hour"], peak["mean"]),
        xytext=(0, 12), textcoords="offset points",
        ha="center", fontsize=9, color=PALETTE["accent"], fontweight="bold",
    )
    ax.set_title(t("chart_hourly", lang))
    ax.set_xlabel(t("axis_hour", lang))
    ax.set_ylabel(t("axis_rentals", lang))
    ax.set_xticks(list(range(0, 24, 2)))
    ax.set_xlim(-0.5, 23.5)
    ax.yaxis.set_major_locator(MaxNLocator(nbins=6, integer=True))
    return _finish(fig)


# ---------------------------------------------------------------- export help
def to_png_bytes(fig: "Figure", dpi: int = 110) -> bytes:
    """Render a figure to PNG bytes (used for base64 embedding)."""
    buffer = io.BytesIO()
    fig.savefig(buffer, format="png", dpi=dpi, bbox_inches="tight",
                facecolor=PALETTE["surface"])
    return buffer.getvalue()


def save(fig: "Figure", path: str, dpi: int = 110) -> str:
    fig.savefig(path, dpi=dpi, bbox_inches="tight", facecolor=PALETTE["surface"])
    return path


def build_all(dataset, lang: str | None = None) -> dict:
    """Build every figure for a dataset, keyed by a stable name."""
    daily = dataset.daily
    figures = {
        "trend": monthly_trend(daily, lang),
        "weather": group_bar(group_stats(daily, "weathersit", lang=lang),
                             lang, "chart_weather"),
        "season": group_bar(group_stats(daily, "season", lang=lang),
                            lang, "chart_season"),
        "workingday": group_bar(group_stats(daily, "workingday", lang=lang),
                                lang, "chart_workingday"),
        "box": weather_box(daily, "weathersit", lang),
        "corr": correlation_heatmap(correlation_table(daily), lang),
    }
    if dataset.granularity == "hour":
        hourly = hourly_curve(hourly_table(dataset.df), lang)
        if hourly is not None:
            figures["hourly"] = hourly
    return {name: fig for name, fig in figures.items() if fig is not None}
