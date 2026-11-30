# Bike-Sharing Demand Analysis System

A desktop application (Traditional Chinese / English) that reads a bike-sharing
rental CSV, validates it, compares demand across weather, season and day type,
draws the charts and exports a self-contained HTML report.

* Course: UNI 2002BEW Co-creating with AI — Individual Assignment 2
* Data: UCI Machine Learning Repository, *Bike Sharing Dataset* (id 275),
  Capital Bikeshare, Washington D.C., 2011–2012
* Interface: tkinter · Analysis: pandas · Charts: matplotlib

---

## 1. Quick start

```bat
pip install -r requirements.txt

REM modular edition
python main.py
python main.py data\day.csv

REM single-file edition (identical features)
python dist\bike_app_single.py
python dist\bike_app_single.py data\day.csv
```

The dataset shipped in `data/` is the official UCI file set: `day.csv` (731 days),
`hour.csv` (17 379 hours) and the original `Readme.txt`.

Then click **Open CSV** and choose `day.csv` (daily) or `hour.csv` (hourly).
The Hourly curve tab only fills in for `hour.csv`; every other tab works for
both, because hourly rows are aggregated to daily totals first.

## 2. What it does

| Requirement (from the specification) | Where it lives |
| --- | --- |
| Read daily CSV files in the specified format | `loader.load()` — encoding and separator sniffing, header normalisation |
| Check missing fields, duplicate dates, invalid values, classification codes | `loader.load()` — every finding becomes a bilingual `Issue`, listed in the *Data validation* panel and in the report |
| Rental volumes grouped by weather, season, working day | `analyzer.group_stats()` — n / sum / mean / median / std / min / max / share |
| Monthly trend and grouped comparison charts | `charts.py` — 7 figures, all embedded in the GUI |
| Export an HTML report | `report.build_html()` — one standalone file, charts inlined as base64 |
| Provide an operation guide | Help button in the window, `README.md`, and `docs/Operation Guide.docx` |

Non-functional requirements:

* **Performance** — 731 daily rows analyse in well under a second; a 17 379-row
  hourly file is aggregated and drawn in about two seconds.
* **Usability** — no command line needed, no coding knowledge required; the
  language button swaps the whole interface.
* **Reliability** — bad input never raises into the user's face: unreadable
  files, missing columns, broken dates and negative counts are reported as
  readable messages, and the analysis either continues with the valid rows or
  stops with an explanation.
* **Maintainability** — one module per concern, so a new factor (for example
  wind gust) means adding a column to `analyzer` and one function in `charts`.
* **Compatibility** — any CSV whose date and rental-count columns can be
  recognised; UCI column names, `;`/tab separators, and UTF-8/cp950/Big5 encodings
  are all accepted.

## 3. Project structure

```
bike_demand_system/
├─ main.py                    entry point (modular edition)
├─ bike_demand/
│  ├─ __init__.py
│  ├─ i18n.py                 bilingual strings + CJK font detection
│  ├─ loader.py               reading, column detection, validation, daily roll-up
│  ├─ analyzer.py             group statistics, trend, correlation, KPI, findings
│  ├─ charts.py               seven matplotlib figures (returned, never shown)
│  ├─ report.py               HTML report + CSV export
│  └─ gui.py                  tkinter window
├─ build_single_file.py       flattens the package into dist/bike_app_single.py
├─ dist/bike_app_single.py    generated single-file edition
├─ data/                      day.csv, hour.csv, original Readme.txt
├─ docs/Operation Guide.docx  printable operation guide
├─ docs/example-report.html   sample output produced from data/day.csv
├─ docs/images/               screenshots used in the guide
├─ tools/build_guide.py       regenerates the guide
├─ tests/run_checks.py        self-checks (loader, charts, report, both editions)
├─ requirements.txt
└─ README.md
```

Run the self-checks at any time:

```bat
python tests\run_checks.py
```

## 4. Validation rules

| Check | Level | Effect |
| --- | --- | --- |
| Date or rental-count column missing | error | analysis stops with a message |
| Date cannot be parsed | warning | those rows are excluded |
| Duplicate date (or date + hour) | warning | first occurrence kept |
| `cnt` not numeric / negative | warning | those rows are excluded |
| Category code outside its domain (season 1–4, weathersit 1–4, holiday/workingday 0–1, month 1–12, weekday 0–6, hour 0–23) | warning | code is blanked, row kept, group statistics skip it |
| Weather variables outside a plausible range | warning | value is blanked |
| `cnt` ≠ `casual` + `registered` | warning | reported only |
| Date later than today | info | reported only |

## 5. Outputs

* **HTML report** — header with dataset facts, KPI cards, key findings, seven
  charts, the group tables and the validation list. Charts are embedded, so the
  single `.html` file is enough.
* **Statistics CSV** — `group_stats_weathersit.csv`, `group_stats_season.csv`,
  `group_stats_workingday.csv`, `monthly_trend.csv`, `hourly_profile.csv`
  (UTF-8 with BOM, so Excel opens them correctly).

## 6. Troubleshooting

| Symptom | Fix |
| --- | --- |
| Charts show a matplotlib hint | `pip install matplotlib` |
| Chinese characters appear as boxes | Microsoft JhengHei (微軟正黑體) or another CJK font must be installed; the app picks it automatically |
| "Missing required column(s)" | the file needs a date column and a count column; rename them to `dteday` / `cnt` if needed |
| Everything shows a warning about category codes | the file probably uses text labels instead of 1–4 codes |
| The window opens but stays empty | open a CSV first — nothing is drawn before a dataset exists |

## 7. Data citation

Fanaee-T, H. and Gama, J. (2013) *Event labeling combining ensemble detectors
and background knowledge*, Progress in Artificial Intelligence, pp. 1–15,
Springer. Dataset: <https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset>

---

## 繁體中文摘要

本系統讀取共享單車租借 CSV，檢查缺欄、重複日期、非法數值與無效分類代碼，
依天氣狀況、季節與日類型計算租借量統計，繪製七張圖表，並匯出一份可直接提交的
HTML 報告。介面為 tkinter 視窗，右上角可切換繁體中文與 English。

* 安裝：`pip install -r requirements.txt`
* 啟動：`python main.py`（模組版）或 `python dist\bike_app_single.py`（單檔版）
* 操作：按「開啟 CSV 檔」選 `day.csv` 或 `hour.csv` → 右側八個頁籤看圖表與明細
  → 按「匯出 HTML 報告」或「匯出統計 CSV」
* 說明：視窗內「說明」按鈕、本 README、以及 `docs/Operation Guide.docx`
