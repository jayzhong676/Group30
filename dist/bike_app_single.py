"""Bike-sharing demand analysis system - single-file edition.

Generated from the ``bike_demand`` package by ``build_single_file.py``; edit the
package and rebuild rather than editing this file by hand.

Usage::

    python bike_app_single.py                # open the interface
    python bike_app_single.py day.csv        # open a dataset straight away

Requirements: Python 3.10+, tkinter (bundled with Python on Windows),
pandas and matplotlib (``pip install pandas matplotlib``).
"""


from __future__ import annotations


# ============================================================================
# module: i18n
# ============================================================================
"""Bilingual resources (Traditional Chinese / English) and font helpers.

Every user-visible string lives in ``TR`` keyed by a stable identifier, so the
GUI, the charts and the HTML report all switch language from a single place.
"""


DEFAULT_LANG = "zh"
LANGS = ("zh", "en")

_state = {"lang": DEFAULT_LANG}

#: Preferred UI / plot fonts, Traditional Chinese first.
FONT_CANDIDATES = (
    "Microsoft JhengHei UI",
    "Microsoft JhengHei",
    "PingFang TC",
    "Noto Sans CJK TC",
    "Noto Sans TC",
    "Source Han Sans TC",
    "PMingLiU",
    "MingLiU",
    "Microsoft YaHei UI",
    "Microsoft YaHei",
    "SimSun",
    "Segoe UI",
)


TR = {
    # ---------------------------------------------------------------- app shell
    "app_title": {"zh": "共享單車需求分析系統", "en": "Bike-Sharing Demand Analysis System"},
    "app_tagline": {
        "zh": "依天氣、季節與工作日分析租借需求，支援車輛調度決策",
        "en": "Rental demand by weather, season and day type, to support fleet rebalancing",
    },
    "app_author": {"zh": "UNI 2002BEW 個人作業", "en": "UNI 2002BEW Individual Assignment"},
    # ---------------------------------------------------------------- toolbar
    "btn_open": {"zh": "開啟 CSV 檔", "en": "Open CSV"},
    "btn_export_html": {"zh": "匯出 HTML 報告", "en": "Export HTML report"},
    "btn_export_csv": {"zh": "匯出統計 CSV", "en": "Export statistics CSV"},
    "btn_help": {"zh": "說明", "en": "Help"},
    "btn_lang": {"zh": "English", "en": "繁體中文"},
    # ---------------------------------------------------------------- sidebar
    "lbl_dataset": {"zh": "資料檔", "en": "Dataset"},
    "lbl_no_file": {"zh": "尚未載入檔案", "en": "No file loaded"},
    "lbl_rows": {"zh": "記錄數", "en": "Records"},
    "lbl_days": {"zh": "天數", "en": "Days"},
    "lbl_period": {"zh": "期間", "en": "Period"},
    "lbl_granularity": {"zh": "資料粒度", "en": "Granularity"},
    "gran_day": {"zh": "日度", "en": "Daily"},
    "gran_hour": {"zh": "小時級（已按日彙總分析）", "en": "Hourly (aggregated to daily)"},
    "lbl_issues": {"zh": "資料檢核", "en": "Data validation"},
    "lbl_kpi": {"zh": "需求概況", "en": "Demand overview"},
    "kpi_total": {"zh": "總租借次數", "en": "Total rentals"},
    "kpi_avg": {"zh": "日均租借", "en": "Average per day"},
    "kpi_peak": {"zh": "最高單日", "en": "Peak day"},
    "kpi_low": {"zh": "最低單日", "en": "Lowest day"},
    "kpi_days": {"zh": "分析天數", "en": "Days analysed"},
    # ---------------------------------------------------------------- tabs
    "tab_trend": {"zh": "月度趨勢", "en": "Monthly trend"},
    "tab_weather": {"zh": "天氣分組", "en": "Weather"},
    "tab_season": {"zh": "季節分組", "en": "Season"},
    "tab_workingday": {"zh": "日類型分組", "en": "Day type"},
    "tab_box": {"zh": "天氣分布", "en": "Weather spread"},
    "tab_corr": {"zh": "相關性", "en": "Correlation"},
    "tab_hourly": {"zh": "24 小時曲線", "en": "Hourly curve"},
    "tab_table": {"zh": "分組明細", "en": "Group details"},
    # ---------------------------------------------------------------- tables
    "th_group": {"zh": "分組", "en": "Group"},
    "th_n": {"zh": "筆數", "en": "n"},
    "th_sum": {"zh": "總和", "en": "Sum"},
    "th_mean": {"zh": "平均", "en": "Mean"},
    "th_median": {"zh": "中位數", "en": "Median"},
    "th_std": {"zh": "標準差", "en": "Std. dev."},
    "th_min": {"zh": "最小", "en": "Min"},
    "th_max": {"zh": "最大", "en": "Max"},
    "th_share": {"zh": "佔比", "en": "Share"},
    "th_level": {"zh": "等級", "en": "Level"},
    "th_message": {"zh": "說明", "en": "Message"},
    # ---------------------------------------------------------------- groups
    "group_season": {"zh": "季節", "en": "Season"},
    "group_weathersit": {"zh": "天氣狀況", "en": "Weather situation"},
    "group_workingday": {"zh": "日類型", "en": "Day type"},
    "group_holiday": {"zh": "假日", "en": "Holiday"},
    "group_weekday": {"zh": "星期", "en": "Weekday"},
    "group_mnth": {"zh": "月份", "en": "Month"},
    "group_yr": {"zh": "年份", "en": "Year"},
    "group_hr": {"zh": "小時", "en": "Hour"},
    # ---------------------------------------------------------------- codes
    "code_season_1": {"zh": "春季", "en": "Spring"},
    "code_season_2": {"zh": "夏季", "en": "Summer"},
    "code_season_3": {"zh": "秋季", "en": "Autumn"},
    "code_season_4": {"zh": "冬季", "en": "Winter"},
    "code_weathersit_1": {"zh": "晴朗／少雲", "en": "Clear / few clouds"},
    "code_weathersit_2": {"zh": "有霧／多雲", "en": "Mist / cloudy"},
    "code_weathersit_3": {"zh": "小雨或小雪", "en": "Light rain or snow"},
    "code_weathersit_4": {"zh": "大雨或大雪", "en": "Heavy rain or snow"},
    "code_workingday_0": {"zh": "非工作日", "en": "Non-working day"},
    "code_workingday_1": {"zh": "工作日", "en": "Working day"},
    "code_holiday_0": {"zh": "非假日", "en": "Not a holiday"},
    "code_holiday_1": {"zh": "假日", "en": "Holiday"},
    "code_weekday_0": {"zh": "週日", "en": "Sunday"},
    "code_weekday_1": {"zh": "週一", "en": "Monday"},
    "code_weekday_2": {"zh": "週二", "en": "Tuesday"},
    "code_weekday_3": {"zh": "週三", "en": "Wednesday"},
    "code_weekday_4": {"zh": "週四", "en": "Thursday"},
    "code_weekday_5": {"zh": "週五", "en": "Friday"},
    "code_weekday_6": {"zh": "週六", "en": "Saturday"},
    # ---------------------------------------------------------------- charts
    "chart_trend": {
        "zh": "每月平均每日租借量（按年度比較）",
        "en": "Average daily rentals by month, 2011 vs 2012",
    },
    "chart_weather": {"zh": "不同天氣狀況的平均每日租借量", "en": "Average daily rentals by weather situation"},
    "chart_season": {"zh": "不同季節的平均每日租借量", "en": "Average daily rentals by season"},
    "chart_workingday": {"zh": "工作日與非工作日的平均每日租借量", "en": "Average daily rentals by day type"},
    "chart_box": {"zh": "各天氣狀況下的每日租借量分布", "en": "Daily rental distribution by weather situation"},
    "chart_corr": {"zh": "環境變數與租借量的相關係數", "en": "Correlation between weather variables and rentals"},
    "chart_hourly": {"zh": "各時段的平均租借量", "en": "Average rentals by hour of day"},
    "axis_day": {"zh": "每日租借量（次）", "en": "Daily rentals"},
    "axis_rentals": {"zh": "平均租借量（次）", "en": "Average rentals"},
    "axis_month": {"zh": "月份", "en": "Month"},
    "axis_hour": {"zh": "小時", "en": "Hour of day"},
    "axis_group": {"zh": "分組", "en": "Group"},
    # ---------------------------------------------------------------- issues
    "level_error": {"zh": "錯誤", "en": "Error"},
    "level_warning": {"zh": "警告", "en": "Warning"},
    "level_info": {"zh": "提示", "en": "Info"},
    "issue_ok": {"zh": "未發現資料問題", "en": "No data problems found"},
    "issue_file_not_found": {"zh": "找不到檔案：{path}", "en": "File not found: {path}"},
    "issue_empty_file": {"zh": "檔案沒有任何資料列", "en": "The file contains no data rows"},
    "issue_read_failed": {"zh": "讀取失敗：{err}", "en": "Failed to read the file: {err}"},
    "issue_missing_required": {
        "zh": "缺少必要欄位：{cols}（需含日期與租借量）",
        "en": "Missing required column(s): {cols} (a date and a rental count are needed)",
    },
    "issue_missing_optional": {
        "zh": "缺少可選欄位，相關分析已停用：{cols}",
        "en": "Optional column(s) missing, related analysis disabled: {cols}",
    },
    "issue_bad_date": {
        "zh": "{n} 筆日期無法解析，已排除",
        "en": "{n} row(s) had an unparsable date and were excluded",
    },
    "issue_dup_date": {
        "zh": "發現 {n} 筆重複日期，已保留第一筆",
        "en": "{n} duplicate date(s) found, first occurrence kept",
    },
    "issue_bad_numeric": {
        "zh": "欄位 {col} 有 {n} 筆非數值，已排除",
        "en": "Column {col} has {n} non-numeric value(s); those rows were excluded",
    },
    "issue_negative": {
        "zh": "欄位 {col} 有 {n} 筆負值，已排除",
        "en": "Column {col} has {n} negative value(s); those rows were excluded",
    },
    "issue_out_of_range": {
        "zh": "欄位 {col} 有 {n} 筆超出合理範圍（{lo}–{hi}）",
        "en": "Column {col} has {n} value(s) outside the plausible range ({lo}-{hi})",
    },
    "issue_bad_code": {
        "zh": "欄位 {col} 有 {n} 筆無效分類代碼（允許：{allowed}）",
        "en": "Column {col} has {n} invalid category code(s) (allowed: {allowed})",
    },
    "issue_cnt_mismatch": {
        "zh": "{n} 筆資料的 cnt 與 casual + registered 不一致",
        "en": "{n} row(s) where cnt is not equal to casual + registered",
    },
    "issue_future_date": {
        "zh": "{n} 筆日期晚於今天",
        "en": "{n} date(s) later than today",
    },
    "issue_hour_missing": {
        "zh": "未找到小時欄位，24 小時曲線已停用",
        "en": "No hour column found, the hourly curve is disabled",
    },
    # ---------------------------------------------------------------- status
    "status_ready": {"zh": "就緒：請開啟 CSV 檔", "en": "Ready: open a CSV file"},
    "status_loaded": {"zh": "已載入 {n} 筆記錄", "en": "Loaded {n} record(s)"},
    "status_analyzed": {"zh": "分析完成，可匯出報告", "en": "Analysis complete, ready to export"},
    "status_exported": {"zh": "已匯出：{path}", "en": "Exported: {path}"},
    "status_failed": {"zh": "失敗：{err}", "en": "Failed: {err}"},
    "status_working": {"zh": "處理中…", "en": "Working..."},
    # ---------------------------------------------------------------- dialogs
    "dlg_error_title": {"zh": "錯誤", "en": "Error"},
    "dlg_done_title": {"zh": "完成", "en": "Done"},
    "dlg_warn_title": {"zh": "提醒", "en": "Notice"},
    "dlg_open_title": {"zh": "選擇共享單車 CSV 檔", "en": "Select a bike-sharing CSV file"},
    "dlg_html_title": {"zh": "儲存 HTML 報告", "en": "Save HTML report"},
    "dlg_csv_title": {"zh": "選擇匯出資料夾", "en": "Choose an export folder"},
    "msg_no_data": {"zh": "請先開啟 CSV 檔", "en": "Please open a CSV file first"},
    "msg_no_data_chart": {
        "zh": "載入資料後，這裡會顯示圖表",
        "en": "The chart appears here once a dataset is loaded",
    },
    "msg_mpl_missing": {
        "zh": "未安裝 matplotlib，圖表功能不可用。\n請執行：pip install matplotlib",
        "en": "matplotlib is not installed, so charts are unavailable.\nRun: pip install matplotlib",
    },
    "msg_hourly_unavailable": {
        "zh": "目前資料為日度，沒有 24 小時資料",
        "en": "The dataset is daily only, so no hourly profile is available",
    },
    "msg_html_ok": {"zh": "HTML 報告已儲存：\n{path}", "en": "HTML report saved to:\n{path}"},
    "msg_csv_ok": {"zh": "統計 CSV 已儲存到資料夾：\n{path}", "en": "Statistics CSV files saved in:\n{path}"},
    # ---------------------------------------------------------------- report
    "rpt_title": {"zh": "共享單車需求分析報告", "en": "Bike-Sharing Demand Analysis Report"},
    "rpt_subtitle": {
        "zh": "依天氣、季節與工作日分析 Capital Bikeshare 租借需求（2011–2012）",
        "en": "Rental demand of Capital Bikeshare (2011-2012) by weather, season and day type",
    },
    "rpt_sec_overview": {"zh": "資料概況", "en": "Dataset overview"},
    "rpt_sec_kpi": {"zh": "需求摘要", "en": "Demand summary"},
    "rpt_sec_validation": {"zh": "資料檢核結果", "en": "Validation results"},
    "rpt_sec_trend": {"zh": "月度趨勢", "en": "Monthly trend"},
    "rpt_sec_weather": {"zh": "天氣狀況分析", "en": "Weather situation"},
    "rpt_sec_season": {"zh": "季節分析", "en": "Season"},
    "rpt_sec_workingday": {"zh": "日類型分析", "en": "Day type"},
    "rpt_sec_box": {"zh": "需求分布", "en": "Demand spread"},
    "rpt_sec_corr": {"zh": "相關性分析", "en": "Correlation"},
    "rpt_sec_hourly": {"zh": "24 小時需求曲線", "en": "Hourly demand curve"},
    "rpt_sec_table": {"zh": "分組統計明細", "en": "Group statistics table"},
    "rpt_sec_findings": {"zh": "主要發現", "en": "Key findings"},
    "finding_season": {
        "zh": "需求最高的季節是{group}，平均每日 {mean:.0f} 次租借。",
        "en": "The busiest season is {group}, with {mean:.0f} rentals per day on average.",
    },
    "finding_weather": {
        "zh": "平均需求最高的天氣狀況為{group}，每日約 {mean:.0f} 次。",
        "en": "The weather situation with the highest average demand is {group} ({mean:.0f} rentals per day).",
    },
    "finding_workingday": {
        "zh": "需求最高的日類型為{group}，每日約 {mean:.0f} 次。",
        "en": "Demand is highest on {group} days ({mean:.0f} rentals per day).",
    },
    "finding_growth": {
        "zh": "{first} 年至 {last} 年，日均租借量變化 {pct:+.1f}%。",
        "en": "Average daily rentals changed by {pct:+.1f}% between {first} and {last}.",
    },
    "finding_temp": {
        "zh": "溫度與每日租借量的相關係數為 {r:.2f}。",
        "en": "The correlation between temperature and daily rentals is {r:.2f}.",
    },
    "rpt_source": {"zh": "資料來源", "en": "Source"},
    "rpt_rows": {"zh": "記錄數", "en": "Records"},
    "rpt_period": {"zh": "分析期間", "en": "Period"},
    "rpt_generated": {"zh": "產生時間", "en": "Generated"},
    "rpt_footer": {
        "zh": "本報告由共享單車需求分析系統自動產生；統計以每日租借量 cnt 為基礎。",
        "en": "Generated automatically by the Bike-Sharing Demand Analysis System; statistics are based on daily rental counts (cnt).",
    },
    # ---------------------------------------------------------------- help
    "help_title": {"zh": "操作說明", "en": "Operation guide"},
    "help_body": {
        "zh": """【系統用途】
本系統分析共享單車租借資料，比較天氣、季節與日類型對租借需求的影響，協助調度人員判斷何時、何地需要增減車輛。

【操作步驟】
1. 按「開啟 CSV 檔」，選擇 day.csv（日度）或 hour.csv（小時級）。
   系統會自動辨識欄位名稱；小時級資料會先按日彙總，再進行日度分析。
2. 載入後左側會顯示記錄數、天數、期間與資料粒度。
   若發現缺欄、重複日期、非法數值或無效分類代碼，會列在「資料檢核」區塊。
3. 右側八個頁籤分別顯示：
   月度趨勢、天氣分組、季節分組、日類型分組、天氣分布、相關性、24 小時曲線、分組明細。
4. 按「匯出 HTML 報告」，得到一份可直接提交或列印的報告（圖表已內嵌，單一檔案）。
5. 按「匯出統計 CSV」，得到三份 CSV：天氣分組、季節分組、日類型分組的統計明細。

【讀懂圖表】
・柱狀圖：每組的平均每日租借量，柱頂數字為平均值，右側百分比為該組佔總租借量的比例。
・箱線圖：顯示中位數、四分位距與離群值，用來判斷同一天氣下需求是否穩定。
・熱力圖：數值介於 -1 到 1，越接近 1 表示該變數與租借量同向變動越明顯。
・24 小時曲線：只有小時級資料才會有，可看出通勤時段的雙峰。

【常見問題】
・中文顯示成方框：系統會自動選用微軟正黑體等中文字體；若仍異常，請確認系統已安裝中文字體。
・圖表空白並提示缺 matplotlib：請執行 pip install matplotlib。
・日期無法解析：請確認日期欄格式為 YYYY-MM-DD。
・出現大量警告：多為分類代碼超出 1–4 範圍，資料仍會繼續分析，但該列會被排除。""",
        "en": """[What this system does]
It analyses bike-sharing rental data and compares how weather, season and day type affect demand, so operators can decide when to add or remove bikes at a station.

[How to use it]
1. Click "Open CSV" and choose day.csv (daily) or hour.csv (hourly).
   Column names are detected automatically; hourly data is aggregated to daily totals before day-level analysis.
2. The left panel then shows record count, number of days, period and granularity.
   Missing columns, duplicate dates, invalid values or unknown category codes are listed under "Data validation".
3. The eight tabs on the right show: monthly trend, weather, season, day type, weather spread, correlation, hourly curve and the group details table.
4. "Export HTML report" produces one self-contained file with every chart embedded, ready to submit or print.
5. "Export statistics CSV" writes three tables: weather, season and day type group statistics.

[Reading the charts]
- Bar chart: average daily rentals per group; the number on top is the mean, the percentage is the group's share of all rentals.
- Box plot: median, inter-quartile range and outliers, i.e. how stable demand is within one weather situation.
- Heat map: values run from -1 to 1; closer to 1 means the variable moves together with rentals.
- Hourly curve: available for hourly data only, and reveals the two commuting peaks.

[Troubleshooting]
- Chinese characters show as boxes: the system picks a CJK font automatically; install one if it still fails.
- Empty charts with a matplotlib hint: run pip install matplotlib.
- Dates fail to parse: make sure the date column uses YYYY-MM-DD.
- Many warnings: usually category codes outside the 1-4 range; analysis continues but those rows are dropped.""",
    },
    "help_close": {"zh": "關閉", "en": "Close"},
    # ---------------------------------------------------------------- misc
    "none": {"zh": "—", "en": "-"},
    "yes": {"zh": "是", "en": "Yes"},
    "no": {"zh": "否", "en": "No"},
}


def set_lang(lang: str) -> None:
    if lang in LANGS:
        _state["lang"] = lang


def get_lang() -> str:
    return _state["lang"]


def other_lang() -> str:
    return "en" if _state["lang"] == "zh" else "zh"


def t(key: str, lang: str | None = None, **kwargs) -> str:
    """Return the text for *key* in *lang* (defaults to the active language)."""
    lang = lang or _state["lang"]
    entry = TR.get(key)
    if entry is None:
        return key
    text = entry.get(lang) or entry.get(DEFAULT_LANG) or key
    if kwargs:
        try:
            text = text.format(**kwargs)
        except (KeyError, IndexError):
            pass
    return text


def code_label(column: str, value, lang: str | None = None) -> str:
    """Translate a category code (season 1, weathersit 3, ...) into a label."""
    try:
        ivalue = int(value)
    except (TypeError, ValueError):
        return str(value)
    key = f"code_{column}_{ivalue}"
    entry = TR.get(key)
    if entry is None:
        return str(value)
    return t(key, lang)


def detect_font(families) -> str:
    """Pick the first available CJK-friendly family from *families*."""
    available = {str(f) for f in families}
    for name in FONT_CANDIDATES:
        if name in available:
            return name
    return "Segoe UI"


def tk_font_family(root=None) -> str:
    """Best Tk font family for the current system (needs a Tk root)."""
    try:
        import tkinter.font as tkfont

        if root is not None:
            families = tkfont.families(root)
        else:
            families = tkfont.families()
    except Exception:
        return "Segoe UI"
    return detect_font(families)


_plot_font_cache: dict[str, str] = {}


def plot_font() -> str:
    """Best font family available to matplotlib."""
    if "name" in _plot_font_cache:
        return _plot_font_cache["name"]
    name = "DejaVu Sans"
    try:
        from matplotlib import font_manager

        available = {f.name for f in font_manager.fontManager.ttflist}
        name = detect_font(available)
    except Exception:
        name = "DejaVu Sans"
    _plot_font_cache["name"] = name
    return name

# ============================================================================
# module: loader
# ============================================================================
"""CSV reading, column detection, validation and daily aggregation.

The loader is deliberately defensive: any file whose date and rental-count
columns can be recognised is accepted, and every problem found is reported as
an :class:`Issue` instead of raising, so the GUI can show a readable list.
"""


import os
import re
from dataclasses import dataclass, field
from datetime import date

import pandas as pd

# (package import removed: from .i18n import t)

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

# ============================================================================
# module: analyzer
# ============================================================================
"""Statistics behind every chart and table.

Each function takes plain DataFrames and returns plain DataFrames, so the GUI,
the HTML report and the CSV export all share exactly the same numbers.
"""


import pandas as pd

# (package import removed: from .i18n import code_label)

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

# ============================================================================
# module: charts
# ============================================================================
"""Chart builders.

Every function returns a :class:`matplotlib.figure.Figure` (never opens a
window), so the same figure can be embedded in tkinter, saved as PNG or base64
encoded into the HTML report.  matplotlib is optional: when it is missing the
GUI shows a readable hint instead of crashing.
"""


import io

import pandas as pd

# (package import removed: from .analyzer import correlation_table, group_stats, hourly_table, month_pivot, month_table)
# (package import removed: from .i18n import code_label, t)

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
# (package import removed: from .i18n import plot_font)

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

# ============================================================================
# module: report
# ============================================================================
"""HTML report and CSV export.

The report is a single self-contained file: charts are embedded as base64 PNGs,
so it can be e-mailed or submitted without any extra folders.
"""


import base64
import html
import os
from datetime import datetime

import pandas as pd

# (package import removed: from .analyzer import group_stats, hourly_table, key_findings, kpis, month_table)
# (package import removed: from .charts import HAS_MPL, to_png_bytes)
# (package import removed: from .i18n import t)

GROUP_TABLES = (
    ("weathersit", "weather", "rpt_sec_weather"),
    ("season", "season", "rpt_sec_season"),
    ("workingday", "workingday", "rpt_sec_workingday"),
)

CSV_HEADERS = ("code", "group", "n", "sum", "mean", "median", "std", "min", "max", "share")

CSS = """
:root{
  --ink:#1f2933; --muted:#64748b; --line:#e2e8f0; --surface:#ffffff;
  --bg:#f4f6f8; --accent:#0f766e; --accent-soft:#ccfbf1;
  --warn:#b45309; --warn-bg:#fef3c7; --error:#b91c1c; --error-bg:#fee2e2;
  --info:#1d4ed8; --info-bg:#dbeafe;
}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
  font-family:"Microsoft JhengHei","PingFang TC","Noto Sans TC","Segoe UI",system-ui,sans-serif;
  line-height:1.65;font-size:15px}
.wrap{max-width:1000px;margin:0 auto;padding:32px 24px 56px}
header.hero{background:linear-gradient(135deg,#0f766e,#0f766e 55%,#155e75);
  color:#f8fafc;border-radius:18px;padding:30px 32px;margin-bottom:22px;
  box-shadow:0 10px 30px rgba(15,118,110,.18)}
header.hero h1{margin:0 0 6px;font-size:26px;letter-spacing:.4px}
header.hero p{margin:0;color:#d7f5ef;font-size:14px}
.chips{display:flex;flex-wrap:wrap;gap:10px;margin-top:18px}
.chip{background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.22);
  border-radius:999px;padding:5px 13px;font-size:12.5px;color:#ecfeff}
h2{font-size:18px;margin:34px 0 12px;padding-left:11px;border-left:4px solid var(--accent)}
.card{background:var(--surface);border:1px solid var(--line);border-radius:14px;
  padding:20px 22px;box-shadow:0 2px 10px rgba(15,23,42,.04)}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:14px}
.kpi{background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:16px 18px}
.kpi .label{font-size:12px;color:var(--muted);letter-spacing:.4px;text-transform:uppercase}
.kpi .value{font-size:23px;font-weight:700;color:var(--accent);margin-top:6px}
.kpi .hint{font-size:12px;color:var(--muted);margin-top:2px}
table{width:100%;border-collapse:collapse;font-size:13.5px;margin-top:6px}
th,td{padding:9px 11px;border-bottom:1px solid var(--line);text-align:right}
th:first-child,td:first-child{text-align:left}
thead th{background:#f8fafc;color:var(--muted);font-weight:600;font-size:12.5px;
  letter-spacing:.3px;text-transform:uppercase}
tbody tr:hover{background:#f8fafc}
img.chart{width:100%;height:auto;border-radius:10px;display:block;
  border:1px solid var(--line);background:#fff}
.issues{list-style:none;padding:0;margin:0;display:flex;flex-direction:column;gap:8px}
.issues li{display:flex;gap:10px;align-items:flex-start;padding:10px 12px;
  border-radius:10px;font-size:13.5px}
.tag{font-size:11.5px;font-weight:700;padding:2px 9px;border-radius:999px;white-space:nowrap}
.lv-error{background:var(--error-bg);color:var(--error)}
.lv-warning{background:var(--warn-bg);color:var(--warn)}
.lv-info{background:var(--info-bg);color:var(--info)}
.ok{background:#dcfce7;color:#15803d}
ul.findings{margin:0;padding-left:20px}
ul.findings li{margin:6px 0}
.grid2{display:grid;grid-template-columns:1fr;gap:16px}
footer{margin-top:40px;color:var(--muted);font-size:12.5px;text-align:center}
@media print{body{background:#fff}.card{box-shadow:none}header.hero{box-shadow:none}
  h2{page-break-after:avoid}img.chart{page-break-inside:avoid}}
"""


def _fmt(value, digits: int = 0) -> str:
    try:
        if value is None or value != value:  # NaN
            return "—"
        if digits == 0:
            return f"{value:,.0f}"
        return f"{value:,.{digits}f}"
    except (TypeError, ValueError):
        return str(value)


def _table(stats: pd.DataFrame, lang: str | None = None) -> str:
    if stats is None or stats.empty:
        return f'<p class="muted">{html.escape(t("msg_no_data_chart", lang))}</p>'
    head = "".join(
        f"<th>{html.escape(t(key, lang))}</th>"
        for key in ("th_group", "th_n", "th_sum", "th_mean", "th_median",
                    "th_std", "th_min", "th_max", "th_share")
    )
    rows = []
    for row in stats.itertuples(index=False):
        rows.append(
            "<tr>"
            f"<td>{html.escape(str(row.group))}</td>"
            f"<td>{_fmt(row.n)}</td>"
            f"<td>{_fmt(row.sum)}</td>"
            f"<td>{_fmt(row.mean)}</td>"
            f"<td>{_fmt(row.median)}</td>"
            f"<td>{_fmt(row.std, 1)}</td>"
            f"<td>{_fmt(row.min)}</td>"
            f"<td>{_fmt(row.max)}</td>"
            f"<td>{_fmt(row.share * 100, 1)}%</td>"
            "</tr>"
        )
    return f"<table><thead><tr>{head}</tr></thead><tbody>{''.join(rows)}</tbody></table>"


def _issues_block(dataset, lang: str | None = None) -> str:
    if not dataset.issues:
        return (f'<ul class="issues"><li><span class="tag ok">'
                f'{html.escape(t("issue_ok", lang))}</span></li></ul>')
    items = []
    for issue in dataset.issues:
        css = {"error": "lv-error", "warning": "lv-warning"}.get(issue.level, "lv-info")
        label = {"error": "level_error", "warning": "level_warning"}.get(issue.level, "level_info")
        items.append(
            f'<li><span class="tag {css}">{html.escape(t(label, lang))}</span>'
            f"<span>{html.escape(issue.text(lang))}</span></li>"
        )
    return f'<ul class="issues">{"".join(items)}</ul>'


def _image(figures: dict, name: str, lang: str | None = None) -> str:
    fig = figures.get(name) if figures else None
    if fig is None:
        hint = t("msg_mpl_missing", lang) if not HAS_MPL else t("msg_no_data_chart", lang)
        return f'<p class="muted">{html.escape(hint)}</p>'
    data = base64.b64encode(to_png_bytes(fig)).decode("ascii")
    return f'<img class="chart" alt="{html.escape(name)}" src="data:image/png;base64,{data}">'


def build_html(dataset, figures: dict, path: str, lang: str | None = None) -> str:
    """Write a standalone HTML report and return its path."""
    daily = dataset.daily
    kpi = kpis(daily)
    generated = datetime.now().strftime("%Y-%m-%d %H:%M")
    period = "—"
    if dataset.start is not None and dataset.end is not None:
        period = f"{dataset.start:%Y-%m-%d} → {dataset.end:%Y-%m-%d}"
    granularity = t("gran_hour", lang) if dataset.granularity == "hour" else t("gran_day", lang)

    def _day_text(value) -> str:
        try:
            return f"{value:%Y-%m-%d}"
        except (TypeError, ValueError):
            return "—"

    peak_day_text = _day_text(kpi.get("peak_day"))
    low_day_text = _day_text(kpi.get("low_day"))

    findings = key_findings(dataset, lang)
    findings_html = "".join(
        f"<li>{html.escape(t(key, lang, **params))}</li>" for key, params in findings
    ) or f"<li>{html.escape(t('msg_no_data_chart', lang))}</li>"

    sections: list[str] = []

    sections.append(f"""
<h2>{html.escape(t('rpt_sec_kpi', lang))}</h2>
<div class="kpis">
  <div class="kpi"><div class="label">{html.escape(t('kpi_total', lang))}</div>
    <div class="value">{_fmt(kpi['total'])}</div></div>
  <div class="kpi"><div class="label">{html.escape(t('kpi_days', lang))}</div>
    <div class="value">{_fmt(kpi['days'])}</div></div>
  <div class="kpi"><div class="label">{html.escape(t('kpi_avg', lang))}</div>
    <div class="value">{_fmt(kpi['avg'])}</div></div>
  <div class="kpi"><div class="label">{html.escape(t('kpi_peak', lang))}</div>
    <div class="value">{_fmt(kpi['peak_value'])}</div>
    <div class="hint">{peak_day_text}</div></div>
  <div class="kpi"><div class="label">{html.escape(t('kpi_low', lang))}</div>
    <div class="value">{_fmt(kpi['low_value'])}</div>
    <div class="hint">{low_day_text}</div></div>
</div>""")

    sections.append(
        f"<h2>{html.escape(t('rpt_sec_findings', lang))}</h2>"
        f'<div class="card"><ul class="findings">{findings_html}</ul></div>'
    )

    sections.append(
        f"<h2>{html.escape(t('rpt_sec_trend', lang))}</h2>"
        f'<div class="card">{_image(figures, "trend", lang)}</div>'
    )

    for column, chart_key, title_key in GROUP_TABLES:
        stats = group_stats(daily, column, lang=lang)
        sections.append(
            f"<h2>{html.escape(t(title_key, lang))}</h2>"
            f'<div class="card">{_image(figures, chart_key, lang)}'
            f"<h2 style=\"font-size:15px;border:0;padding:0;margin:18px 0 6px\">"
            f"{html.escape(t('rpt_sec_table', lang))}</h2>"
            f"{_table(stats, lang)}</div>"
        )

    sections.append(
        f"<h2>{html.escape(t('rpt_sec_box', lang))}</h2>"
        f'<div class="card">{_image(figures, "box", lang)}</div>'
    )
    sections.append(
        f"<h2>{html.escape(t('rpt_sec_corr', lang))}</h2>"
        f'<div class="card">{_image(figures, "corr", lang)}</div>'
    )
    if dataset.granularity == "hour":
        sections.append(
            f"<h2>{html.escape(t('rpt_sec_hourly', lang))}</h2>"
            f'<div class="card">{_image(figures, "hourly", lang)}</div>'
        )

    sections.append(
        f"<h2>{html.escape(t('rpt_sec_validation', lang))}</h2>"
        f'<div class="card">{_issues_block(dataset, lang)}</div>'
    )

    meta_rows = [
        (t("rpt_source", lang), dataset.name),
        (t("rpt_rows", lang), f"{len(dataset.df):,}"),
        (t("rpt_period", lang), period),
        (t("lbl_granularity", lang), granularity),
        (t("rpt_generated", lang), generated),
    ]
    chips = "".join(
        f'<span class="chip">{html.escape(label)} · {html.escape(str(value))}</span>'
        for label, value in meta_rows
    )
    overview_rows = "".join(
        f"<tr><td>{html.escape(label)}</td><td style=\"text-align:right\">"
        f"{html.escape(str(value))}</td></tr>"
        for label, value in meta_rows
    )
    overview_html = f'<div class="card"><table><tbody>{overview_rows}</tbody></table></div>'

    document = f"""<!DOCTYPE html>
<html lang="{'zh-Hant' if lang == 'zh' else 'en'}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(t('rpt_title', lang))}</title>
<style>{CSS}</style>
</head>
<body>
<div class="wrap">
  <header class="hero">
    <h1>{html.escape(t('rpt_title', lang))}</h1>
    <p>{html.escape(t('rpt_subtitle', lang))}</p>
    <div class="chips">{chips}</div>
  </header>
  <h2>{html.escape(t('rpt_sec_overview', lang))}</h2>
  {overview_html}
  {''.join(sections)}
  <footer>{html.escape(t('rpt_footer', lang))} · {generated}</footer>
</div>
</body>
</html>
"""

    directory = os.path.dirname(os.path.abspath(path))
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(document)
    return path


def export_csv(dataset, directory: str, lang: str | None = None) -> list[str]:
    """Write the group statistics tables as UTF-8 CSV files."""
    os.makedirs(directory, exist_ok=True)
    written: list[str] = []
    daily = dataset.daily

    targets = [
        ("group_stats_weathersit.csv", group_stats(daily, "weathersit", lang=lang)),
        ("group_stats_season.csv", group_stats(daily, "season", lang=lang)),
        ("group_stats_workingday.csv", group_stats(daily, "workingday", lang=lang)),
        ("monthly_trend.csv", month_table(daily)),
        ("hourly_profile.csv", hourly_table(dataset.df)),
    ]
    for filename, table in targets:
        if table is None or table.empty:
            continue
        frame = table.copy()
        if "share" in frame.columns:
            frame["share"] = (frame["share"] * 100).round(2)
        output = os.path.join(directory, filename)
        frame.to_csv(output, index=False, encoding="utf-8-sig")
        written.append(output)
    return written

# ============================================================================
# module: gui
# ============================================================================
"""tkinter desktop interface.

Layout: a slim header with the actions, a left panel with dataset facts,
validation findings and KPI cards, and a notebook with one tab per chart plus a
group-details table.  Every visible string goes through :mod:`i18n`, so the
language button retranslates the whole window in place.
"""


import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

# (package import removed: from .analyzer import group_stats, kpis)
# (package import removed: from .charts import HAS_MPL, build_all)
# (package import removed: from .loader import Dataset, describe, load)
# (package import removed: from .report import build_html, export_csv)
# (package import removed: from .i18n import get_lang, other_lang, set_lang, t, tk_font_family)

BG = "#EDF1F5"
CARD = "#FFFFFF"
INK = "#1F2933"
MUTED = "#64748B"
ACCENT = "#0F766E"
ACCENT_HOVER = "#115E59"
ACCENT_SOFT = "#CCFBF1"
BORDER = "#DCE3EA"
ERROR = "#B91C1C"
WARNING = "#B45309"
INFO = "#1D4ED8"

TAB_KEYS = (
    ("trend", "tab_trend"),
    ("weather", "tab_weather"),
    ("season", "tab_season"),
    ("workingday", "tab_workingday"),
    ("box", "tab_box"),
    ("corr", "tab_corr"),
    ("hourly", "tab_hourly"),
    ("table", "tab_table"),
)

TABLE_GROUPS = ("weathersit", "season", "workingday")


def _num(value, digits: int = 0) -> str:
    try:
        if value is None or value != value:
            return "—"
        if digits == 0:
            return f"{value:,.0f}"
        return f"{value:,.{digits}f}"
    except (TypeError, ValueError):
        return str(value)


class BikeApp:
    """Main window."""

    def __init__(self, root: tk.Tk, initial_file: str | None = None):
        self.root = root
        self.dataset: Dataset | None = None
        self.figures: dict = {}
        self._texts: list[tuple[tk.Widget, str]] = []
        self._table_titles: list[tuple[ttk.Notebook, tk.Widget, str]] = []
        self._chart_frames: dict[str, tk.Frame] = {}
        self._tree_headings: dict[str, str] = {}
        self._busy = False

        self.font_family = tk_font_family(root)
        self.root.title(t("app_title"))
        self.root.configure(bg=BG)
        self.root.geometry("1240x800")
        self.root.minsize(1060, 680)

        self._setup_style()
        self._build()
        self._retranslate()
        if initial_file:
            self.root.after(120, lambda: self.load_file(initial_file))
        self.root.after(200, self._draw_placeholders)

    # ------------------------------------------------------------------ style
    def _setup_style(self) -> None:
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        family = self.font_family
        style.configure(".", font=(family, 10), background=BG, foreground=INK)
        style.configure("TFrame", background=BG)
        style.configure("Card.TFrame", background=CARD, relief="flat")
        style.configure("TLabel", background=BG, foreground=INK, font=(family, 10))
        style.configure("Card.TLabel", background=CARD, foreground=INK)
        style.configure("Muted.TLabel", background=CARD, foreground=MUTED, font=(family, 9))
        style.configure("CardTitle.TLabel", background=CARD, foreground=MUTED,
                        font=(family, 9, "bold"))
        style.configure("KpiValue.TLabel", background=CARD, foreground=ACCENT,
                        font=(family, 17, "bold"))
        style.configure("KpiLabel.TLabel", background=CARD, foreground=MUTED,
                        font=(family, 9))
        style.configure("TButton", font=(family, 10), padding=(12, 6))
        style.configure("Accent.TButton", background=ACCENT, foreground="#FFFFFF",
                        borderwidth=0, focuscolor=ACCENT)
        style.map("Accent.TButton",
                  background=[("active", ACCENT_HOVER), ("disabled", "#94A3B8")])
        style.configure("Ghost.TButton", background="#E2E8F0", foreground=INK,
                        borderwidth=0)
        style.map("Ghost.TButton", background=[("active", "#CBD5E1")])
        style.configure("TNotebook", background=BG, borderwidth=0, tabmargins=(4, 6, 4, 0))
        style.configure("TNotebook.Tab", font=(family, 10), padding=(14, 8),
                        background="#E2E8F0", foreground=MUTED)
        style.map("TNotebook.Tab",
                  background=[("selected", CARD)],
                  foreground=[("selected", ACCENT)])
        style.configure("Treeview", font=(family, 9), rowheight=26,
                        background=CARD, fieldbackground=CARD, borderwidth=0)
        style.configure("Treeview.Heading", font=(family, 9, "bold"),
                        background="#F1F5F9", foreground=MUTED, relief="flat")
        style.map("Treeview", background=[("selected", ACCENT_SOFT)],
                  foreground=[("selected", INK)])
        style.configure("TCombobox", font=(family, 9), padding=4)
        style.configure("Horizontal.TProgressbar", background=ACCENT,
                        troughcolor="#E2E8F0", borderwidth=0)

    # ------------------------------------------------------------------ build
    def _build(self) -> None:
        self._build_header()
        body = tk.Frame(self.root, bg=BG)
        body.pack(fill="both", expand=True, padx=14, pady=(4, 0))

        sidebar = tk.Frame(body, bg=BG, width=322)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        self._build_sidebar(sidebar)

        right = tk.Frame(body, bg=BG)
        right.pack(side="left", fill="both", expand=True, padx=(14, 0))
        self._build_tabs(right)

        self._build_statusbar()

    def _build_header(self) -> None:
        header = tk.Frame(self.root, bg=ACCENT, height=74)
        header.pack(fill="x")
        header.pack_propagate(False)

        left = tk.Frame(header, bg=ACCENT)
        left.pack(side="left", padx=20, pady=12)
        title = tk.Label(left, text="", bg=ACCENT, fg="#FFFFFF",
                         font=(self.font_family, 16, "bold"), anchor="w")
        title.pack(anchor="w")
        subtitle = tk.Label(left, text="", bg=ACCENT, fg=ACCENT_SOFT,
                            font=(self.font_family, 9), anchor="w")
        subtitle.pack(anchor="w")
        self._texts.append((title, "app_title"))
        self._texts.append((subtitle, "app_tagline"))

        actions = tk.Frame(header, bg=ACCENT)
        actions.pack(side="right", padx=18)

        self.btn_open = ttk.Button(actions, style="Accent.TButton", command=self.open_dialog)
        self.btn_html = ttk.Button(actions, style="Ghost.TButton", command=self.export_html)
        self.btn_csv = ttk.Button(actions, style="Ghost.TButton", command=self.export_stats_csv)
        self.btn_help = ttk.Button(actions, style="Ghost.TButton", command=self.show_help)
        self.btn_lang = ttk.Button(actions, style="Ghost.TButton", command=self.toggle_language)
        for button in (self.btn_open, self.btn_html, self.btn_csv, self.btn_help, self.btn_lang):
            button.pack(side="left", padx=4)
        self._texts += [
            (self.btn_open, "btn_open"),
            (self.btn_html, "btn_export_html"),
            (self.btn_csv, "btn_export_csv"),
            (self.btn_help, "btn_help"),
        ]

    def _card(self, parent, title_key: str) -> tk.Frame:
        shell = tk.Frame(parent, bg=CARD, highlightbackground=BORDER,
                         highlightthickness=1)
        shell.pack(fill="x", pady=(0, 12))
        heading = tk.Label(shell, text=t(title_key), bg=CARD, fg=MUTED,
                           font=(self.font_family, 9, "bold"), anchor="w")
        heading.pack(fill="x", padx=14, pady=(11, 6))
        self._texts.append((heading, title_key))
        return shell

    def _build_sidebar(self, parent) -> None:
        # ---- dataset facts
        card = self._card(parent, "lbl_dataset")
        body = tk.Frame(card, bg=CARD)
        body.pack(fill="x", padx=14, pady=(0, 12))
        self.lbl_file = tk.Label(body, text=t("lbl_no_file"), bg=CARD, fg=INK,
                                 font=(self.font_family, 10, "bold"),
                                 anchor="w", justify="left", wraplength=270)
        self.lbl_file.pack(fill="x")

        facts = tk.Frame(body, bg=CARD)
        facts.pack(fill="x", pady=(8, 0))
        facts.columnconfigure(1, weight=1)
        self.fact_values: dict[str, tk.Label] = {}
        for row, (key, field) in enumerate((
            ("lbl_rows", "rows"),
            ("lbl_days", "days"),
            ("lbl_period", "period"),
            ("lbl_granularity", "granularity"),
        )):
            label = tk.Label(facts, text=t(key), bg=CARD, fg=MUTED,
                             font=(self.font_family, 9), anchor="w")
            label.grid(row=row, column=0, sticky="w", pady=1)
            value = tk.Label(facts, text="—", bg=CARD, fg=INK,
                             font=(self.font_family, 9), anchor="e")
            value.grid(row=row, column=1, sticky="e", pady=1)
            self._texts.append((label, key))
            self.fact_values[field] = value

        # ---- KPI
        card = self._card(parent, "lbl_kpi")
        grid = tk.Frame(card, bg=CARD)
        grid.pack(fill="x", padx=12, pady=(0, 12))
        self.kpi_values: dict[str, tk.Label] = {}
        kpi_rows = (
            ("kpi_total", "total"),
            ("kpi_avg", "avg"),
            ("kpi_peak", "peak"),
            ("kpi_low", "low"),
        )
        for index, (key, field) in enumerate(kpi_rows):
            cell = tk.Frame(grid, bg=CARD)
            cell.grid(row=index // 2, column=index % 2, sticky="nsew", padx=4, pady=4)
            label = tk.Label(cell, text=t(key), bg=CARD, fg=MUTED,
                             font=(self.font_family, 8), anchor="w")
            label.pack(fill="x")
            value = tk.Label(cell, text="—", bg=CARD, fg=ACCENT,
                             font=(self.font_family, 14, "bold"), anchor="w")
            value.pack(fill="x")
            self._texts.append((label, key))
            self.kpi_values[field] = value
        grid.columnconfigure(0, weight=1)
        grid.columnconfigure(1, weight=1)

        # ---- validation findings
        card = self._card(parent, "lbl_issues")
        holder = tk.Frame(card, bg=CARD)
        holder.pack(fill="both", expand=True, padx=10, pady=(0, 12))
        self.issue_tree = ttk.Treeview(holder, columns=("message",), show="headings",
                                       height=7, selectmode="none")
        self.issue_tree.heading("message", text=t("th_message"))
        self.issue_tree.column("message", anchor="w", width=280)
        self.issue_tree.tag_configure("error", foreground=ERROR)
        self.issue_tree.tag_configure("warning", foreground=WARNING)
        self.issue_tree.tag_configure("info", foreground=INFO)
        self.issue_tree.pack(side="left", fill="both", expand=True)
        scroll = ttk.Scrollbar(holder, orient="vertical", command=self.issue_tree.yview)
        scroll.pack(side="right", fill="y")
        self.issue_tree.configure(yscrollcommand=scroll.set)

    def _build_tabs(self, parent) -> None:
        self.notebook = ttk.Notebook(parent)
        self.notebook.pack(fill="both", expand=True)

        for name, key in TAB_KEYS:
            frame = tk.Frame(self.notebook, bg=CARD)
            self.notebook.add(frame, text=t(key))
            self._table_titles.append((self.notebook, frame, key))
            if name == "table":
                self._build_table_tab(frame)
            else:
                self._chart_frames[name] = frame

    def _build_table_tab(self, frame) -> None:
        bar = tk.Frame(frame, bg=CARD)
        bar.pack(fill="x", padx=16, pady=(12, 4))
        self.lbl_group = tk.Label(bar, text=t("th_group"), bg=CARD, fg=MUTED,
                                  font=(self.font_family, 9))
        self.lbl_group.pack(side="left", padx=(0, 8))
        self._texts.append((self.lbl_group, "th_group"))

        self.group_var = tk.StringVar()
        self.combo_group = ttk.Combobox(bar, textvariable=self.group_var, state="readonly",
                                        width=22, height=6)
        self.combo_group.pack(side="left")
        self.combo_group.bind("<<ComboboxSelected>>", lambda _event: self._fill_table())

        holder = tk.Frame(frame, bg=CARD)
        holder.pack(fill="both", expand=True, padx=16, pady=(4, 14))
        columns = ("group", "n", "sum", "mean", "median", "std", "min", "max", "share")
        self.table = ttk.Treeview(holder, columns=columns, show="headings")
        widths = {"group": 190, "n": 60, "sum": 90, "mean": 80, "median": 80,
                  "std": 70, "min": 70, "max": 70, "share": 70}
        for column in columns:
            self.table.heading(column, text="")
            self.table.column(column, width=widths[column], anchor="e" if column != "group" else "w")
        self.table.pack(side="left", fill="both", expand=True)
        scroll = ttk.Scrollbar(holder, orient="vertical", command=self.table.yview)
        scroll.pack(side="right", fill="y")
        self.table.configure(yscrollcommand=scroll.set)

    def _build_statusbar(self) -> None:
        bar = tk.Frame(self.root, bg="#E2E8F0", height=30)
        bar.pack(fill="x", side="bottom")
        bar.pack_propagate(False)
        self.status = tk.Label(bar, text=t("status_ready"), bg="#E2E8F0", fg=MUTED,
                               font=(self.font_family, 9), anchor="w")
        self.status.pack(side="left", padx=14)
        self.progress = ttk.Progressbar(bar, mode="indeterminate", length=120)
        self.progress.pack(side="right", padx=14, pady=6)

    # --------------------------------------------------------------- actions
    def open_dialog(self) -> None:
        path = filedialog.askopenfilename(
            parent=self.root,
            title=t("dlg_open_title"),
            filetypes=[("CSV", "*.csv"), ("All files", "*.*")],
        )
        if path:
            self.load_file(path)

    def load_file(self, path: str) -> None:
        if self._busy:
            return
        self._busy = True
        self._set_status(t("status_working"), busy=True)
        self.root.update_idletasks()
        try:
            dataset = load(path)
        except Exception as exc:  # noqa: BLE001 - last-resort guard, never crash
            messagebox.showerror(t("dlg_error_title"), str(exc), parent=self.root)
            self._set_status(t("status_failed", err=exc))
            self._reset_panels()
            return
        finally:
            self._busy = False
            self.progress.stop()

        self.dataset = dataset
        if dataset.daily.empty:
            self._set_status(t("status_ready"))
            messages = "\n".join(issue.text(get_lang()) for issue in dataset.issues) or t("msg_no_data")
            messagebox.showerror(t("dlg_error_title"), messages, parent=self.root)
            self._reset_panels()
            self._clear_chart_frames()
            self._draw_placeholders()
            return

        self._refresh_panels()
        self.figures = build_all(dataset, get_lang())
        self._render_charts()
        self._fill_table()
        self._set_status(f"{describe(dataset, get_lang())} · {t("status_analyzed")}")

    def _refresh_panels(self) -> None:
        dataset = self.dataset
        if dataset is None:
            return
        self.lbl_file.configure(text=dataset.name)
        self.fact_values["rows"].configure(text=f"{len(dataset.df):,}")
        self.fact_values["days"].configure(text=f"{dataset.days:,}")
        if dataset.start is not None and dataset.end is not None:
            period = f"{dataset.start:%Y-%m-%d}\n{dataset.end:%Y-%m-%d}"
        else:
            period = "—"
        self.fact_values["period"].configure(text=period)
        self.fact_values["granularity"].configure(
            text=t("gran_hour", get_lang()) if dataset.granularity == "hour"
            else t("gran_day", get_lang())
        )

        kpi = kpis(dataset.daily)
        self.kpi_values["total"].configure(text=_num(kpi["total"]))
        self.kpi_values["avg"].configure(text=_num(kpi["avg"]))
        self.kpi_values["peak"].configure(text=_num(kpi["peak_value"]))
        self.kpi_values["low"].configure(text=_num(kpi["low_value"]))
        self._fill_issues()

    def _fill_issues(self) -> None:
        for row in self.issue_tree.get_children():
            self.issue_tree.delete(row)
        if self.dataset is None:
            return
        for issue in self.dataset.issues:
            self.issue_tree.insert("", "end", values=(issue.text(get_lang()),), tags=(issue.level,))
        if not self.dataset.issues:
            self.issue_tree.insert("", "end", values=(t("issue_ok", get_lang()),), tags=("info",))

    def _group_key(self) -> str:
        index = self.combo_group.current()
        if 0 <= index < len(TABLE_GROUPS):
            return TABLE_GROUPS[index]
        return TABLE_GROUPS[0]

    def _fill_table(self) -> None:
        if self.dataset is None:
            return
        for row in self.table.get_children():
            self.table.delete(row)
        stats = group_stats(self.dataset.daily, self._group_key(), lang=get_lang())
        for row in stats.itertuples(index=False):
            self.table.insert("", "end", values=(
                row.group,
                _num(row.n),
                _num(row.sum),
                _num(row.mean),
                _num(row.median),
                _num(row.std, 1),
                _num(row.min),
                _num(row.max),
                f"{row.share * 100:.1f}%",
            ))

    # ---------------------------------------------------------------- charts
    def _clear_chart_frames(self) -> None:
        for frame in self._chart_frames.values():
            for child in frame.winfo_children():
                child.destroy()

    def _draw_placeholders(self) -> None:
        if self.dataset is not None and HAS_MPL:
            return
        hint = t("msg_no_data_chart")
        if not HAS_MPL:
            hint = t("msg_mpl_missing")
        for frame in self._chart_frames.values():
            label = tk.Label(frame, text=hint, bg=CARD, fg=MUTED,
                             font=(self.font_family, 11), justify="center")
            label.pack(expand=True)

    def _render_charts(self) -> None:
        if not HAS_MPL:
            self._clear_chart_frames()
            self._draw_placeholders()
            return
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

        self._clear_chart_frames()
        for name, frame in self._chart_frames.items():
            figure = self.figures.get(name)
            if figure is None:
                hint = t("msg_mpl_missing") if not HAS_MPL else t("msg_no_data_chart")
                if name == "hourly" and self.dataset is not None and self.dataset.granularity == "day":
                    hint = t("msg_hourly_unavailable")
                tk.Label(frame, text=hint, bg=CARD, fg=MUTED,
                         font=(self.font_family, 11), justify="center").pack(expand=True)
                continue
            canvas = FigureCanvasTkAgg(figure, master=frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=8)

    # --------------------------------------------------------------- exports
    def export_html(self) -> None:
        if self.dataset is None or self.dataset.daily.empty:
            messagebox.showinfo(t("dlg_warn_title"), t("msg_no_data"), parent=self.root)
            return
        default = os.path.splitext(self.dataset.name)[0] + "_report.html"
        path = filedialog.asksaveasfilename(
            parent=self.root, title=t("dlg_html_title"), defaultextension=".html",
            initialfile=default, filetypes=[("HTML", "*.html")],
        )
        if not path:
            return
        self._set_status(t("status_working"), busy=True)
        self.root.update_idletasks()
        try:
            figures = self.figures or build_all(self.dataset, get_lang())
            build_html(self.dataset, figures, path, get_lang())
        except Exception as exc:  # noqa: BLE001
            self._set_status(t("status_failed", err=exc))
            messagebox.showerror(t("dlg_error_title"), str(exc), parent=self.root)
            return
        finally:
            self.progress.stop()
        self._set_status(t("status_exported", path=path))
        messagebox.showinfo(t("dlg_done_title"), t("msg_html_ok", path=path), parent=self.root)

    def export_stats_csv(self) -> None:
        if self.dataset is None or self.dataset.daily.empty:
            messagebox.showinfo(t("dlg_warn_title"), t("msg_no_data"), parent=self.root)
            return
        directory = filedialog.askdirectory(parent=self.root, title=t("dlg_csv_title"))
        if not directory:
            return
        try:
            written = export_csv(self.dataset, directory, get_lang())
        except Exception as exc:  # noqa: BLE001
            self._set_status(t("status_failed", err=exc))
            messagebox.showerror(t("dlg_error_title"), str(exc), parent=self.root)
            return
        self._set_status(t("status_exported", path=directory))
        messagebox.showinfo(t("dlg_done_title"),
                            t("msg_csv_ok", path=directory) + f"\n({len(written)})",
                            parent=self.root)

    # ------------------------------------------------------------------ help
    def show_help(self) -> None:
        window = tk.Toplevel(self.root)
        window.title(t("help_title"))
        window.geometry("760x620")
        window.configure(bg=CARD)
        window.transient(self.root)

        text = tk.Text(window, wrap="word", bg=CARD, fg=INK, relief="flat",
                       font=(self.font_family, 10), padx=22, pady=18,
                       spacing1=2, spacing3=5)
        text.insert("1.0", t("help_body"))
        text.configure(state="disabled")
        text.pack(fill="both", expand=True)
        ttk.Button(window, text=t("help_close"), command=window.destroy).pack(pady=10)

    # --------------------------------------------------------------- language
    def toggle_language(self) -> None:
        set_lang(other_lang())
        self._retranslate()
        if self.dataset is not None:
            self._refresh_panels()
            self.figures = build_all(self.dataset, get_lang())
            if HAS_MPL:
                self._render_charts()
            self._fill_table()
            self._set_status(t("status_analyzed"))
        else:
            self._set_status(t("status_ready"))
            self.root.after(10, self._redraw_placeholders)

    def _redraw_placeholders(self) -> None:
        for frame in self._chart_frames.values():
            for child in frame.winfo_children():
                child.destroy()
        self._draw_placeholders()

    def _retranslate(self) -> None:
        self.root.title(t("app_title"))
        for widget, key in self._texts:
            try:
                widget.configure(text=t(key))
            except tk.TclError:
                continue
        for notebook, frame, key in self._table_titles:
            notebook.tab(frame, text=t(key))
        self.btn_lang.configure(text=t("btn_lang"))
        self.issue_tree.heading("message", text=t("th_message"))
        headings = {
            "group": "th_group", "n": "th_n", "sum": "th_sum", "mean": "th_mean",
            "median": "th_median", "std": "th_std", "min": "th_min",
            "max": "th_max", "share": "th_share",
        }
        for column, key in headings.items():
            self.table.heading(column, text=t(key))

        current = self.combo_group.current()
        if current < 0:
            current = 0
        labels = [t(f"group_{name}") for name in TABLE_GROUPS]
        self.combo_group.configure(values=labels)
        self.combo_group.current(current)
        self.group_var.set(labels[current])

    def _set_status(self, message: str, busy: bool = False) -> None:
        self.status.configure(text=message)
        if busy:
            self.progress.start(12)
        else:
            self.progress.stop()

    def _reset_panels(self) -> None:
        self.lbl_file.configure(text=t("lbl_no_file"))
        for label in self.fact_values.values():
            label.configure(text="—")
        for label in self.kpi_values.values():
            label.configure(text="—")
        for row in self.issue_tree.get_children():
            self.issue_tree.delete(row)
        for row in self.table.get_children():
            self.table.delete(row)


def run(initial_file: str | None = None) -> None:
    root = tk.Tk()
    BikeApp(root, initial_file)
    root.mainloop()



def main(argv: list[str] | None = None) -> int:
    """Command-line entry point."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Bike-sharing demand analysis system (tkinter GUI).",
    )
    parser.add_argument(
        "csv",
        nargs="?",
        help="optional CSV file to open on start-up (day.csv or hour.csv)",
    )
    args = parser.parse_args(argv)
    run(args.csv)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
