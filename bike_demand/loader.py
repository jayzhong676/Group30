"""CSV reading, column detection, validation and daily aggregation.

The loader is deliberately defensive: any file whose date and rental-count
columns can be recognised is accepted, and every problem found is reported as
an :class:`Issue` instead of raising, so the GUI can show a readable list.
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from datetime import date

import pandas as pd

from .i18n import t

# canonical name -> accepted spellings (compared after normalisation)
COLUMN_ALIASES = {
    "dteday": ["dteday", "date", "datetime", "day", "rentdate", "日期"],
    "cnt": ["cnt", "count", "total", "totalcount", "rentals", "y", "租借量", "租借次數"],
    "casual": ["casual", "casualusers", "casualcount"],
    "registered": ["registered", "registeredusers", "registeredcount"],
    "season": ["season"],
    "yr": ["yr", "year"],
    "mnth": ["mnth", "month"],
    "hr": ["hr", "hour"],
    "holiday": ["holiday", "isholiday"],
    "weekday": ["weekday", "dayofweek", "weekdayname"],
    "workingday": ["workingday", "isworkingday", "workday"],
    "weathersit": ["weathersit", "weathersituation", "weather", "weathercode"],
    "temp": ["temp", "temperature"],
    "atemp": ["atemp", "feeltemp", "feelsliketemperature"],
    "hum": ["hum", "humidity"],
    "windspeed": ["windspeed", "windspeednormalised", "wind"],
}

REQUIRED = ("dteday", "cnt")

CATEGORY_DOMAINS = {
    "season": [1, 2, 3, 4],
    "weathersit": [1, 2, 3, 4],
    "holiday": [0, 1],
    "workingday": [0, 1],
    "yr": [0, 1],
    "mnth": list(range(1, 13)),
    "weekday": list(range(0, 7)),
    "hr": list(range(0, 24)),
}

GROUP_COLUMNS = ("weathersit", "season", "workingday", "holiday", "weekday", "mnth", "yr")

ENCODINGS = ("utf-8-sig", "utf-8", "cp950", "big5", "gbk", "cp1252", "latin-1")


@dataclass
class Issue:
    """One validation finding, translated lazily for the active language."""

    level: str  # "error" | "warning" | "info"
    key: str
    params: dict = field(default_factory=dict)

    def text(self, lang: str | None = None) -> str:
        return t(self.key, lang, **self.params)


@dataclass
class Dataset:
    """A loaded, validated dataset plus everything the GUI needs to show."""

    path: str
    df: pd.DataFrame            # native granularity (hourly rows stay hourly)
    daily: pd.DataFrame         # always one row per calendar day
    granularity: str            # "day" | "hour"
    columns: dict               # canonical -> actual header in the file
    issues: list                # list[Issue]
    raw_rows: int = 0
    dropped_rows: int = 0
    load_seconds: float = 0.0

    @property
    def name(self) -> str:
        return os.path.basename(self.path)

    @property
    def days(self) -> int:
        return int(len(self.daily))

    @property
    def start(self):
        if self.daily.empty:
            return None
        return self.daily["dteday"].min()

    @property
    def end(self):
        if self.daily.empty:
            return None
        return self.daily["dteday"].max()

    def has(self, canonical: str) -> bool:
        return canonical in self.columns

    def has_group(self, canonical: str) -> bool:
        return canonical in self.columns and canonical in self.daily.columns

    @property
    def errors(self) -> list:
        return [i for i in self.issues if i.level == "error"]

    @property
    def warnings(self) -> list:
        return [i for i in self.issues if i.level == "warning"]


# --------------------------------------------------------------------- helpers
def normalise_header(name) -> str:
    """Lower-case a header and strip spaces, underscores and dashes."""
    return re.sub(r"[\s_\-./]", "", str(name)).strip().lower()


def detect_columns(df: pd.DataFrame) -> dict:
    """Map canonical names onto the actual CSV headers."""
    lookup = {}
    for actual in df.columns:
        lookup.setdefault(normalise_header(actual), actual)
    found = {}
    for canonical, aliases in COLUMN_ALIASES.items():
        for alias in aliases:
            key = normalise_header(alias)
            if key in lookup:
                found[canonical] = lookup[key]
                break
    return found


def _read_with_encoding(path: str, encoding: str) -> pd.DataFrame:
    return pd.read_csv(path, encoding=encoding)


def read_csv_file(path: str) -> pd.DataFrame:
    """Read a CSV trying several encodings and separators."""
    last_error: Exception | None = None
    for encoding in ENCODINGS:
        try:
            df = _read_with_encoding(path, encoding)
        except (UnicodeDecodeError, UnicodeError) as exc:
            last_error = exc
            continue
        except pd.errors.ParserError as exc:
            last_error = exc
            continue
        except pd.errors.EmptyDataError as exc:
            raise exc
        if df.shape[1] == 1:  # wrong separator guess, try the usual suspects
            for sep in (";", "\t", "|"):
                try:
                    alt = pd.read_csv(path, encoding=encoding, sep=sep)
                except Exception:
                    continue
                if alt.shape[1] > 1:
                    df = alt
                    break
        df.columns = [str(c).strip() for c in df.columns]
        df = df.loc[:, [c for c in df.columns if not normalise_header(c).startswith("unnamed")]]
        return df
    raise ValueError(str(last_error) if last_error else "cannot read file")


def _to_numeric(series: pd.Series) -> pd.Series:
    return pd.to_numeric(series, errors="coerce")


def _plausible_bounds(series: pd.Series) -> tuple[float, float] | None:
    """Guess plausible bounds for a normalised or physical weather column.

    The median decides the scale, so a single wild value cannot flip a
    normalised column into the "Celsius" branch.
    """
    values = series.dropna()
    if values.empty:
        return None
    median = float(values.median())
    if 0.0 <= median <= 1.5:        # already normalised (UCI style)
        return (-0.05, 1.2)
    if -40.0 <= median <= 120.0:    # percentages / Celsius
        return (-40.0, 120.0)
    return None


# --------------------------------------------------------------------- loading
def load(path: str) -> Dataset:
    """Read, validate and prepare *path*; never raises for bad data."""
    if not os.path.isfile(path):
        return Dataset(
            path=path,
            df=pd.DataFrame(),
            daily=pd.DataFrame(),
            granularity="day",
            columns={},
            issues=[Issue("error", "issue_file_not_found", {"path": path})],
        )

    issues: list[Issue] = []
    try:
        raw = read_csv_file(path)
    except pd.errors.EmptyDataError:
        return Dataset(path, pd.DataFrame(), pd.DataFrame(), "day", {},
                       [Issue("error", "issue_empty_file")])
    except Exception as exc:  # noqa: BLE001 - reported to the user, not raised
        return Dataset(path, pd.DataFrame(), pd.DataFrame(), "day", {},
                       [Issue("error", "issue_read_failed", {"err": exc})])

    raw_rows = int(len(raw))
    if raw_rows == 0:
        return Dataset(path, pd.DataFrame(), pd.DataFrame(), "day", {},
                       [Issue("error", "issue_empty_file")])

    columns = detect_columns(raw)
    missing = [c for c in REQUIRED if c not in columns]
    if missing:
        issues.append(Issue("error", "issue_missing_required", {"cols": ", ".join(missing)}))
        return Dataset(path, raw, pd.DataFrame(), "day", columns, issues, raw_rows, raw_rows)

    optional_missing = [c for c in ("season", "weathersit", "workingday") if c not in columns]
    if optional_missing:
        issues.append(
            Issue("info", "issue_missing_optional", {"cols": ", ".join(optional_missing)})
        )

    df = raw.copy()
    df = df.rename(columns={v: k for k, v in columns.items() if v in df.columns})
    df = df.loc[:, ~df.columns.duplicated()]

    # ---- dates -------------------------------------------------------------
    dates = pd.to_datetime(df["dteday"], errors="coerce", format="mixed")
    bad_dates = int(dates.isna().sum())
    if bad_dates:
        issues.append(Issue("warning", "issue_bad_date", {"n": bad_dates}))
    df = df.loc[dates.notna()].copy()
    df["dteday"] = dates[dates.notna()].dt.normalize()

    if df.empty:
        issues.append(Issue("error", "issue_empty_file"))
        return Dataset(path, df, df, "day", columns, issues, raw_rows, raw_rows)

    # ---- numeric coercion --------------------------------------------------
    numeric_columns = [
        "cnt", "casual", "registered", "temp", "atemp", "hum", "windspeed",
        "season", "yr", "mnth", "hr", "holiday", "weekday", "workingday", "weathersit",
    ]
    for column in numeric_columns:
        if column in df.columns:
            original = df[column]
            coerced = _to_numeric(original)
            bad = int(coerced.isna().sum() - original.isna().sum())
            if bad > 0 and column != "cnt":
                issues.append(
                    Issue("warning", "issue_bad_numeric", {"col": column, "n": bad})
                )
            df[column] = coerced

    # ---- fatal numeric problems on cnt ------------------------------------
    bad_cnt = int(df["cnt"].isna().sum())
    if bad_cnt:
        issues.append(Issue("warning", "issue_bad_numeric", {"col": "cnt", "n": bad_cnt}))
    negative_cnt = int((df["cnt"] < 0).sum())
    if negative_cnt:
        issues.append(Issue("warning", "issue_negative", {"col": "cnt", "n": negative_cnt}))
    valid_cnt = df["cnt"].notna() & (df["cnt"] >= 0)
    df = df.loc[valid_cnt].copy()

    if df.empty:
        issues.append(Issue("error", "issue_empty_file"))
        return Dataset(path, df, df, "day", columns, issues, raw_rows, raw_rows)

    df["cnt"] = df["cnt"].astype(int)
    for column in ("casual", "registered"):
        if column in df.columns:
            df[column] = df[column].fillna(0).clip(lower=0).astype(int)

    # ---- duplicates --------------------------------------------------------
    granularity = "hour" if "hr" in df.columns else "day"
    subset = ["dteday", "hr"] if granularity == "hour" else ["dteday"]
    duplicated = int(df.duplicated(subset=subset).sum())
    if duplicated:
        issues.append(Issue("warning", "issue_dup_date", {"n": duplicated}))
        df = df.drop_duplicates(subset=subset, keep="first")

    # ---- category codes ----------------------------------------------------
    for column, allowed in CATEGORY_DOMAINS.items():
        if column not in df.columns:
            continue
        values = df[column].dropna()
        if values.empty:
            continue
        invalid_rows = df.index[df[column].notna() & ~df[column].round().isin(allowed)]
        if len(invalid_rows):
            issues.append(
                Issue(
                    "warning",
                    "issue_bad_code",
                    {"col": column, "n": int(len(invalid_rows)),
                     "allowed": ", ".join(str(a) for a in allowed)},
                )
            )
            df.loc[invalid_rows, column] = pd.NA

    # ---- weather plausibility ---------------------------------------------
    for column in ("temp", "atemp", "hum", "windspeed"):
        if column not in df.columns:
            continue
        bounds = _plausible_bounds(df[column])
        if not bounds:
            continue
        low, high = bounds
        outside = df[column].notna() & ((df[column] < low) | (df[column] > high))
        if int(outside.sum()):
            issues.append(
                Issue(
                    "warning",
                    "issue_out_of_range",
                    {"col": column, "n": int(outside.sum()),
                     "lo": f"{low:g}", "hi": f"{high:g}"},
                )
            )
            df.loc[outside, column] = pd.NA

    # ---- consistency -------------------------------------------------------
    if {"casual", "registered"} <= set(df.columns):
        mismatch = int((df["cnt"] != df["casual"] + df["registered"]).sum())
        if mismatch:
            issues.append(Issue("warning", "issue_cnt_mismatch", {"n": mismatch}))

    future = int((df["dteday"].dt.date > date.today()).sum())
    if future:
        issues.append(Issue("info", "issue_future_date", {"n": future}))

    # ---- fill derived columns ---------------------------------------------
    df = df.sort_values(["dteday", "hr"] if granularity == "hour" else ["dteday"])
    if "mnth" not in df.columns:
        df["mnth"] = df["dteday"].dt.month
    if "yr" not in df.columns:
        df["yr"] = df["dteday"].dt.year - 2011
    if "weekday" not in df.columns:
        df["weekday"] = (df["dteday"].dt.dayofweek + 1) % 7  # UCI: 0 = Sunday
    if "season" not in df.columns:
        df["season"] = df["dteday"].dt.month.map(_month_to_season)

    daily = aggregate_daily(df, granularity)

    dropped = max(0, raw_rows - int(len(df)))
    return Dataset(
        path=path,
        df=df.reset_index(drop=True),
        daily=daily,
        granularity=granularity,
        columns=columns,
        issues=issues,
        raw_rows=raw_rows,
        dropped_rows=dropped,
    )


def _month_to_season(month) -> float:
    try:
        m = int(month)
    except (TypeError, ValueError):
        return float("nan")
    if m in (3, 4, 5):
        return 1
    if m in (6, 7, 8):
        return 2
    if m in (9, 10, 11):
        return 3
    return 4


def aggregate_daily(df: pd.DataFrame, granularity: str) -> pd.DataFrame:
    """Collapse hourly rows to one row per day (no-op for daily data)."""
    if df.empty:
        return df.copy()
    frame = df.copy()
    if granularity != "hour" or "hr" not in frame.columns:
        frame = frame.drop(columns=["hr"], errors="ignore")
        return frame.reset_index(drop=True)

    grouped = frame.groupby("dteday", sort=True)
    daily = pd.DataFrame(index=grouped.size().index)
    daily["cnt"] = grouped["cnt"].sum()
    for column in ("casual", "registered"):
        if column in frame.columns:
            daily[column] = grouped[column].sum()
    for column in ("temp", "atemp", "hum", "windspeed"):
        if column in frame.columns:
            daily[column] = grouped[column].mean()
    for column in ("season", "mnth", "yr", "weekday", "holiday", "workingday"):
        if column in frame.columns:
            daily[column] = grouped[column].first()
    if "weathersit" in frame.columns:
        daily["weathersit"] = grouped["weathersit"].agg(_mode_or_nan)
    daily["hours"] = grouped.size()
    daily = daily.reset_index().sort_values("dteday").reset_index(drop=True)
    return daily


def _mode_or_nan(series: pd.Series):
    modes = series.dropna().mode()
    return modes.iloc[0] if not modes.empty else pd.NA


def describe(dataset: Dataset, lang: str | None = None) -> str:
    """One-line textual summary, used by the status bar and the report."""
    if dataset.daily.empty or dataset.start is None:
        return t("lbl_no_file", lang)
    period = f"{dataset.start:%Y-%m-%d} → {dataset.end:%Y-%m-%d}"
    return f"{dataset.name} · {dataset.days} {t('lbl_days', lang)} · {period}"
