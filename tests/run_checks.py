"""Self-checks for the bike-sharing demand analysis system.

Run from the project root:

    python tests/run_checks.py

It loads the bundled dataset, feeds the loader deliberately broken rows, renders
every chart, builds both reports and re-runs the analysis through the
single-file edition.  Exit code 0 means everything passed.
"""

from __future__ import annotations

import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import pandas as pd  # noqa: E402  (import after sys.path is prepared)

import bike_demand  # noqa: E402
from bike_demand import charts, loader, report  # noqa: E402
from bike_demand.i18n import code_label, set_lang, t  # noqa: E402

DATA = os.path.join(ROOT, "data")
OUT = os.path.join(tempfile.gettempdir(), "bike_demand_checks")

failures: list[str] = []


def check(name: str, condition: bool, detail: object = "") -> None:
    print(f"  [{'ok  ' if condition else 'FAIL'}] {name} {detail}")
    if not condition:
        failures.append(name)


def messy_dataset() -> str:
    frame = pd.DataFrame({
        "date": ["2011-01-01", "2011-01-01", "2011-01-02", "not-a-date", "2011-01-03", "2011-01-04"],
        "season": [1, 1, 9, 2, 2, 3],
        "weathersit": [1, 1, 2, 2, 5, 3],
        "workingday": [0, 0, 1, 1, 1, 0],
        "temp": [0.3, 0.3, 0.4, 0.4, 0.5, 9.9],
        "hum": [0.8, 0.8, 0.7, 0.7, 0.6, 0.5],
        "windspeed": [0.1, 0.1, 0.2, 0.2, 0.3, 0.4],
        "casual": [10, 10, 20, 20, 30, 40],
        "registered": [90, 90, 180, 180, 270, 360],
        "cnt": [100, 100, 200, 200, -5, 400],
    })
    path = os.path.join(tempfile.gettempdir(), "bike_demand_messy.csv")
    frame.to_csv(path, index=False)
    return path


def main() -> int:
    os.makedirs(OUT, exist_ok=True)

    print("1. loader on the bundled dataset")
    day = loader.load(os.path.join(DATA, "day.csv"))
    hour = loader.load(os.path.join(DATA, "hour.csv"))
    check("day.csv has 731 rows", len(day.df) == 731, len(day.df))
    check("day.csv is daily", day.granularity == "day")
    check("hour.csv has 17 379 rows", len(hour.df) == 17379, len(hour.df))
    check("hour.csv aggregates to 731 days", hour.days == 731, hour.days)
    check("clean files raise no issues", not day.issues and not hour.issues)
    check("total rentals are 3 292 679", int(day.daily["cnt"].sum()) == 3292679)

    print("2. validation catches broken rows")
    messy = loader.load(messy_dataset())
    keys = {issue.key for issue in messy.issues}
    for key in ("issue_bad_date", "issue_dup_date", "issue_bad_code",
                "issue_negative", "issue_out_of_range"):
        check(key, key in keys)
    check("analysis continues with valid rows", messy.days >= 2, messy.days)

    print("3. unusable input is reported, not raised")
    bad = os.path.join(tempfile.gettempdir(), "bike_demand_nocolumns.csv")
    pd.DataFrame({"foo": [1, 2], "bar": [3, 4]}).to_csv(bad, index=False)
    no_columns = loader.load(bad)
    check("missing columns become an error", bool(no_columns.errors))
    check("empty dataset instead of an exception", no_columns.daily.empty)
    check("missing file is handled", bool(loader.load("Z:/nope.csv").errors))

    print("4. charts")
    set_lang("zh")
    figures = charts.build_all(hour, "zh")
    check("matplotlib is available", charts.HAS_MPL)
    check("seven figures for hourly data", len(figures) == 7, sorted(figures))
    check("six figures for daily data", len(charts.build_all(day, "zh")) == 6)
    check("PNG export works", charts.to_png_bytes(figures["trend"])[:4] == b"\x89PNG")

    print("5. report and CSV export")
    zh_report = report.build_html(hour, figures, os.path.join(OUT, "zh.html"), "zh")
    en_report = report.build_html(hour, charts.build_all(hour, "en"),
                                  os.path.join(OUT, "en.html"), "en")
    zh_text = open(zh_report, encoding="utf-8").read()
    check("all seven charts embedded", zh_text.count("data:image/png;base64") == 7)
    check("no placeholder left in the report", "載入資料後" not in zh_text)
    check("english report differs", open(en_report, encoding="utf-8").read() != zh_text)
    written = report.export_csv(hour, OUT, "zh")
    check("five CSV files written", len(written) == 5)
    frame = pd.read_csv(written[0])
    check("CSV round-trip", len(frame) == 3 and "mean" in frame.columns, list(frame.columns))

    print("6. single-file edition")
    sys.path.insert(0, os.path.join(ROOT, "dist"))
    try:
        import bike_app_single as single
    except Exception as exc:  # noqa: BLE001
        check("single-file edition imports", False, exc)
    else:
        single_day = single.load(os.path.join(DATA, "day.csv"))
        check("single: 731 rows", len(single_day.df) == 731)
        check("single: group statistics",
              len(single.group_stats(single_day.daily, "season", lang="en")) == 4)
        single_report = single.build_html(
            single_day, single.build_all(single_day, "en"),
            os.path.join(OUT, "single.html"), "en")
        check("single: HTML report", os.path.getsize(single_report) > 10000)

    print("7. bilingual resources")
    set_lang("zh")
    zh_title = t("app_title")
    set_lang("en")
    check("both languages exist", zh_title != t("app_title"), zh_title)
    check("no half-translated key",
          all("zh" in value and "en" in value for value in bike_demand.i18n.TR.values()))
    check("category labels translate",
          code_label("weathersit", 3, "en") == "Light rain or snow")

    print()
    if failures:
        print("FAILED:", ", ".join(failures))
        return 1
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
