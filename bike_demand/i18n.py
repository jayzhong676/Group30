"""Bilingual resources (Traditional Chinese / English) and font helpers.

Every user-visible string lives in ``TR`` keyed by a stable identifier, so the
GUI, the charts and the HTML report all switch language from a single place.
"""

from __future__ import annotations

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
