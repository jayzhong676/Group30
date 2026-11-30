"""Statistics behind every chart and table.

Each function takes plain DataFrames and returns plain DataFrames, so the GUI,
the HTML report and the CSV export all share exactly the same numbers.
"""

from __future__ import annotations

import pandas as pd

from .i18n import code_label

VALUE_COLUMN = "cnt"
WEATHER_COLUMNS = ("temp", "atemp", "hum", "windspeed", "cnt")

STAT_COLUMNS = ("code", "group", "n", "sum", "mean", "median", "std", "min", "max", "share")


def _empty_stats() -> pd.DataFrame:
    return pd.DataFrame(columns=list(STAT_COLUMNS))


def group_stats(frame: pd.DataFrame, column: str, value: str = VALUE_COLUMN,
                lang: str | None = None) -> pd.DataFrame:
    """Count / sum / mean / median / std / min / max per category of *column*."""
    if frame.empty or column not in frame.columns or value not in frame.columns:
        return _empty_stats()

    subset = frame[[column, value]].dropna(subset=[column])
    if subset.empty:
        return _empty_stats()

    stats = (
        subset.groupby(column, sort=True)[value]
        .agg(n="count", sum="sum", mean="mean", median="median",
             std="std", minimum="min", maximum="max")
        .reset_index()
        .rename(columns={column: "code", "minimum": "min", "maximum": "max"})
    )
    stats["std"] = stats["std"].fillna(0.0)
    total = float(stats["sum"].sum())
    stats["share"] = stats["sum"] / total if total else 0.0
    stats["group"] = stats["code"].map(lambda v: code_label(column, v, lang))
    return stats.loc[:, list(STAT_COLUMNS)].reset_index(drop=True)


def month_table(daily: pd.DataFrame) -> pd.DataFrame:
    """Mean / total rentals for every (year, month) pair."""
    if daily.empty:
        return pd.DataFrame(columns=["year", "month", "n", "mean", "sum"])

    frame = daily[["dteday", "cnt"]].copy()
    frame["year"] = frame["dteday"].dt.year
    frame["month"] = frame["dteday"].dt.month
    table = (
        frame.groupby(["year", "month"])["cnt"]
        .agg(n="count", mean="mean", sum="sum")
        .reset_index()
        .sort_values(["year", "month"])
        .reset_index(drop=True)
    )
    return table


def month_pivot(table: pd.DataFrame) -> pd.DataFrame:
    """Wide view: rows = month, columns = year."""
    if table.empty:
        return pd.DataFrame()
    return table.pivot_table(index="month", columns="year", values="mean")


def hourly_table(df: pd.DataFrame, value: str = VALUE_COLUMN) -> pd.DataFrame:
    """Mean rentals for each hour of the day (hourly datasets only)."""
    if df.empty or "hr" not in df.columns or value not in df.columns:
        return pd.DataFrame(columns=["hour", "n", "mean", "sum"])

    subset = df[["hr", value]].dropna()
    if subset.empty:
        return pd.DataFrame(columns=["hour", "n", "mean", "sum"])

    table = (
        subset.groupby("hr")[value]
        .agg(n="count", mean="mean", sum="sum")
        .reset_index()
        .rename(columns={"hr": "hour"})
    )
    return table.sort_values("hour").reset_index(drop=True)


def correlation_table(daily: pd.DataFrame) -> pd.DataFrame:
    """Pearson correlation matrix for the weather variables and the count."""
    columns = [c for c in WEATHER_COLUMNS if c in daily.columns]
    if len(columns) < 2 or daily.empty:
        return pd.DataFrame()
    return daily[columns].corr(numeric_only=True)


def kpis(daily: pd.DataFrame) -> dict:
    """Headline numbers for the KPI cards and the report."""
    if daily.empty:
        return {
            "total": 0, "days": 0, "avg": 0.0,
            "peak_day": None, "peak_value": 0,
            "low_day": None, "low_value": 0,
            "casual": 0, "registered": 0,
        }
    counts = daily["cnt"]
    peak_index = counts.idxmax()
    low_index = counts.idxmin()
    result = {
        "total": int(counts.sum()),
        "days": int(len(daily)),
        "avg": float(counts.mean()),
        "peak_day": daily.loc[peak_index, "dteday"],
        "peak_value": int(counts.max()),
        "low_day": daily.loc[low_index, "dteday"],
        "low_value": int(counts.min()),
        "casual": int(daily["casual"].sum()) if "casual" in daily.columns else 0,
        "registered": int(daily["registered"].sum()) if "registered" in daily.columns else 0,
    }
    return result


def year_growth(daily: pd.DataFrame):
    """Average daily rentals for the first and last year, plus relative growth."""
    if daily.empty:
        return None
    frame = daily[["dteday", "cnt"]].copy()
    frame["year"] = frame["dteday"].dt.year
    means = frame.groupby("year")["cnt"].mean().sort_index()
    if len(means) < 2:
        return None
    first, last = float(means.iloc[0]), float(means.iloc[-1])
    if first == 0:
        return None
    return {
        "first_year": int(means.index[0]),
        "last_year": int(means.index[-1]),
        "first_mean": first,
        "last_mean": last,
        "growth": (last - first) / first,
    }


def strongest_group(dataset, column: str):
    """Category with the highest mean daily rentals, as (label, mean)."""
    stats = group_stats(dataset.daily, column)
    if stats.empty:
        return None
    best = stats.loc[stats["mean"].idxmax()]
    return {"code": best["code"], "mean": float(best["mean"])}


def key_findings(dataset, lang: str | None = None) -> list[tuple[str, dict]]:
    """A handful of (i18n key, parameters) pairs used by the report."""
    findings: list[tuple[str, dict]] = []
    daily = dataset.daily
    if daily.empty:
        return findings

    for column, key in (
        ("season", "finding_season"),
        ("weathersit", "finding_weather"),
        ("workingday", "finding_workingday"),
    ):
        best = strongest_group(dataset, column)
        if best is not None:
            label = code_label(column, best["code"], lang)
            findings.append((key, {"group": label, "mean": best["mean"]}))
        else:
            findings.append((key, {"group": "—", "mean": 0.0}))

    growth = year_growth(daily)
    if growth:
        findings.append(
            ("finding_growth", {
                "first": growth["first_year"], "last": growth["last_year"],
                "pct": growth["growth"] * 100.0,
            })
        )

    corr = correlation_table(daily)
    if not corr.empty and "temp" in corr.columns and "cnt" in corr.columns:
        findings.append(("finding_temp", {"r": float(corr.loc["temp", "cnt"])}))
    return findings
