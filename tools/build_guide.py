"""Generate the printable operation guide (bilingual docx).

Run:  python tools/build_guide.py
Out:  docs/Operation Guide.docx
"""

from __future__ import annotations

import os

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor, Cm

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "Operation Guide.docx")

ACCENT = RGBColor(0x0F, 0x76, 0x6E)
MUTED = RGBColor(0x64, 0x74, 0x8B)


def set_fonts(document: Document) -> None:
    style = document.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(10.5)
    style.element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft JhengHei")
    style.paragraph_format.space_after = Pt(6)
    style.paragraph_format.line_spacing = 1.25

    for name in ("Heading 1", "Heading 2", "Heading 3", "Title"):
        heading = document.styles[name]
        heading.font.name = "Calibri"
        heading.font.color.rgb = ACCENT
        heading.element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft JhengHei")


def add_page_number(paragraph) -> None:
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.append(begin)
    run._r.append(instr)
    run._r.append(end)


def h1(document: Document, text: str) -> None:
    document.add_heading(text, level=1)


def h2(document: Document, text: str) -> None:
    document.add_heading(text, level=2)


def bilingual(document: Document, english: str, chinese: str) -> None:
    document.add_paragraph(english)
    paragraph = document.add_paragraph()
    run = paragraph.add_run(chinese)
    run.font.size = Pt(10)
    run.font.color.rgb = RGBColor(0x33, 0x41, 0x55)


def bullets(document: Document, items: list[tuple[str, str]]) -> None:
    for english, chinese in items:
        paragraph = document.add_paragraph(style="List Bullet")
        paragraph.add_run(english)
        paragraph.add_run("\n")
        run = paragraph.add_run(chinese)
        run.font.size = Pt(10)
        run.font.color.rgb = RGBColor(0x33, 0x41, 0x55)


def numbered(document: Document, items: list[tuple[str, str]]) -> None:
    for english, chinese in items:
        paragraph = document.add_paragraph(style="List Number")
        paragraph.add_run(english)
        paragraph.add_run("\n")
        run = paragraph.add_run(chinese)
        run.font.size = Pt(10)
        run.font.color.rgb = RGBColor(0x33, 0x41, 0x55)


def table(document: Document, headers: list[str], rows: list[tuple[str, ...]]) -> None:
    grid = document.add_table(rows=1, cols=len(headers))
    grid.style = "Table Grid"
    grid.alignment = WD_TABLE_ALIGNMENT.CENTER
    header_cells = grid.rows[0].cells
    for index, text in enumerate(headers):
        header_cells[index].text = ""
        paragraph = header_cells[index].paragraphs[0]
        run = paragraph.add_run(text)
        run.bold = True
        run.font.size = Pt(9.5)
        run.font.color.rgb = ACCENT
    for row in rows:
        cells = grid.add_row().cells
        for index, text in enumerate(row):
            cells[index].text = ""
            paragraph = cells[index].paragraphs[0]
            run = paragraph.add_run(text)
            run.font.size = Pt(9.5)
    document.add_paragraph()


def add_figure(document: Document, relative_path: str, caption_en: str,
               caption_zh: str, width_cm: float = 15.6) -> None:
    path = os.path.join(ROOT, "docs", "images", relative_path)
    if not os.path.isfile(path):
        return
    picture = document.add_paragraph()
    picture.alignment = WD_ALIGN_PARAGRAPH.CENTER
    picture.add_run().add_picture(path, width=Cm(width_cm))
    caption = document.add_paragraph()
    caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = caption.add_run(f"{caption_en}\n{caption_zh}")
    run.italic = True
    run.font.size = Pt(9)
    run.font.color.rgb = MUTED
    document.add_paragraph()


def build() -> str:
    document = Document()
    set_fonts(document)
    section = document.sections[0]
    section.left_margin = Cm(2.4)
    section.right_margin = Cm(2.4)
    section.top_margin = Cm(2.2)
    section.bottom_margin = Cm(2.0)

    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer.add_run("Bike-Sharing Demand Analysis System  ·  Operation Guide  ·  page ")
    add_page_number(footer)

    # ---------------------------------------------------------------- cover
    title = document.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("Bike-Sharing Demand Analysis System")
    run.bold = True
    run.font.size = Pt(26)
    run.font.color.rgb = ACCENT

    subtitle = document.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitle.add_run("Operation Guide  ·  操作指南")
    run.font.size = Pt(15)
    run.font.color.rgb = MUTED

    meta = document.add_paragraph()
    meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = meta.add_run(
        "Version 1.0  ·  UNI 2002BEW Co-creating with AI — Individual Assignment 2\n"
        "資料集：UCI Bike Sharing Dataset (Capital Bikeshare, Washington D.C., 2011–2012)"
    )
    run.font.size = Pt(10)
    run.font.color.rgb = MUTED
    document.add_paragraph()

    # ---------------------------------------------------------------- 1
    h1(document, "1. What this system does / 系統用途")
    bilingual(
        document,
        "The system reads a bike-sharing rental CSV, checks it for missing fields, duplicate dates, "
        "invalid values and unknown category codes, then compares rental demand across weather, season "
        "and day type. Seven charts are drawn inside the window, and one click produces a self-contained "
        "HTML report plus a set of statistics CSV files.",
        "本系統讀取共享單車租借 CSV，檢查缺欄、重複日期、非法數值與無效分類代碼，"
        "再依天氣狀況、季節與日類型比較租借需求。視窗內繪製七張圖表，"
        "一鍵即可產生可直接提交的 HTML 報告與統計 CSV。",
    )
    bilingual(
        document,
        "It is meant for operations analysts who need to know when demand peaks, how much rain or cold "
        "costs them, and whether weekdays differ from weekends — the questions behind fleet rebalancing.",
        "目標使用者是調度分析人員：需求何時達到高峰、下雨或低溫造成多少損失、"
        "平日與週末是否不同 —— 這些正是車輛調度的核心問題。",
    )

    # ---------------------------------------------------------------- 2
    h1(document, "2. Requirements / 系統需求")
    table(
        document,
        ["Item / 項目", "Requirement / 需求"],
        [
            ("Python", "3.10 or newer (tkinter included with the Windows installer)"),
            ("Libraries", "pandas >= 2.0, matplotlib >= 3.7"),
            ("Screen", "1280 × 800 recommended; the window works from 1060 × 680"),
            ("Data", "day.csv (daily) or hour.csv (hourly) from the UCI dataset, or any CSV "
                     "with a date column and a rental-count column"),
            ("Network", "not required — everything runs offline"),
        ],
    )

    # ---------------------------------------------------------------- 3
    h1(document, "3. Installation / 安裝")
    numbered(
        document,
        [
            ("Open a terminal in the project folder (the one containing main.py).",
             "在包含 main.py 的資料夾開啟終端機。"),
            ("Install the two libraries: pip install -r requirements.txt",
             "安裝兩個套件：pip install -r requirements.txt"),
            ("Check the installation: python -c \"import pandas, matplotlib; print('ok')\"",
             "確認安裝：python -c \"import pandas, matplotlib; print('ok')\""),
        ],
    )
    bilingual(
        document,
        "If pip is not on the PATH, use py -m pip instead of pip. On a machine without internet "
        "access, copy the wheels first and install them with pip install --no-index --find-links <folder>.",
        "若系統找不到 pip，改用 py -m pip。若電腦無法上網，可先下載 wheel 檔，"
        "再以 pip install --no-index --find-links <資料夾> 安裝。",
    )

    # ---------------------------------------------------------------- 4
    h1(document, "4. Starting the application / 啟動")
    table(
        document,
        ["Edition / 版本", "Command / 指令", "Notes / 說明"],
        [
            ("Modular / 模組版", "python main.py",
             "Recommended; the code is split into one module per concern."),
            ("Modular + file", "python main.py data\\day.csv",
             "Opens the dataset immediately after start-up."),
            ("Single file / 單檔版", "python dist\\bike_app_single.py",
             "Identical features in one .py file, easier to copy or submit."),
        ],
    )
    bilingual(
        document,
        "The window opens at 1240 × 800. Nothing is drawn until a dataset is loaded: the chart tabs show "
        "a short hint instead of an empty frame.",
        "視窗以 1240 × 800 開啟。尚未載入資料時，圖表頁籤顯示提示文字，而不是空白畫面。",
    )

    # ---------------------------------------------------------------- 5
    h1(document, "5. Interface tour / 介面導覽")
    table(
        document,
        ["Area / 區域", "What it shows / 內容"],
        [
            ("Header / 頂部", "Title, and five buttons: Open CSV, Export HTML report, "
                              "Export statistics CSV, Help, language switch."),
            ("Dataset card / 資料檔", "File name, record count, number of days, covered period, granularity."),
            ("Demand overview / 需求概況", "Total rentals, average per day, highest and lowest single day."),
            ("Data validation / 資料檢核", "One line per finding, coloured by level: red = error, "
                                           "orange = warning, blue = information."),
            ("Chart tabs / 圖表頁籤", "Monthly trend, Weather, Season, Day type, Weather spread, "
                                      "Correlation, Hourly curve, Group details."),
            ("Group details / 分組明細", "Full statistics table with a drop-down to switch between "
                                         "weather, season and day type."),
            ("Status bar / 狀態列", "What the program is doing, and where the last export was written."),
        ],
    )
    add_figure(
        document, "main-window-trend-zh.png",
        "The main window after loading hour.csv: dataset facts and KPI cards on the left, "
        "the monthly trend chart on the right.",
        "載入 hour.csv 後的主視窗：左側為資料概況與需求摘要，右側為月度趨勢圖。",
    )

    # ---------------------------------------------------------------- 6
    h1(document, "6. Step by step / 操作步驟")
    numbered(
        document,
        [
            ("Click Open CSV and choose day.csv or hour.csv. Column names are detected automatically; "
             "hourly files are aggregated to daily totals before the day-level analysis.",
             "按「開啟 CSV 檔」，選 day.csv 或 hour.csv。欄位名稱會自動辨識；"
             "小時級檔案會先彙總為日度，再進行日度分析。"),
            ("Read the Data validation panel. Errors stop the analysis, warnings mean rows were "
             "cleaned (duplicates removed, bad codes blanked) and the rest was used.",
             "查看「資料檢核」區塊。錯誤會中止分析；警告表示已清理資料"
             "（移除重複、清空無效代碼），其餘資料照常分析。"),
            ("Check the Demand overview card against the figures you expect; the total rentals of "
             "day.csv should be 3,292,679.",
             "核對「需求概況」數字；day.csv 的總租借次數應為 3,292,679。"),
            ("Walk through the seven chart tabs, then open Group details and switch the grouping "
             "with the drop-down.",
             "依序查看七個圖表頁籤，再切到「分組明細」，用下拉選單切換分組。"),
            ("Click Export HTML report, choose a folder and open the .html file in a browser. "
             "Every chart is embedded, so the file can be submitted on its own.",
             "按「匯出 HTML 報告」，選資料夾後用瀏覽器開啟 .html。圖表已內嵌，"
             "單一檔案即可提交。"),
            ("Click Export statistics CSV to obtain the five tables for further work in Excel.",
             "按「匯出統計 CSV」，取得五份可再用 Excel 處理的表格。"),
        ],
    )
    add_figure(
        document, "group-details-table-zh.png",
        "The Group details tab: switch between weather, season and day type with the drop-down.",
        "「分組明細」頁籤：用下拉選單切換天氣、季節與日類型分組。",
    )

    # ---------------------------------------------------------------- 7
    h1(document, "7. Reading the charts / 圖表判讀")
    table(
        document,
        ["Chart / 圖表", "How to read it / 判讀方式", "Decision it supports / 對應決策"],
        [
            ("Monthly trend / 月度趨勢",
             "One line per year, average daily rentals per month; the summer hump and the "
             "winter trough show seasonality.",
             "Seasonal fleet size and maintenance windows."),
            ("Weather / 天氣分組",
             "Bars are average daily rentals; the percentage under each label is that group's "
             "share of all rentals.",
             "How much rain and mist cost, and how many bikes to keep ready."),
            ("Season / 季節分組",
             "Same bar design, one bar per season.",
             "Seasonal staffing and bike redistribution."),
            ("Day type / 日類型分組",
             "Working day versus non-working day averages.",
             "Weekend capacity and commuter-oriented positioning."),
            ("Weather spread / 天氣分布",
             "Box plot: the box is the middle half of days, the line is the median, dots are "
             "outliers.",
             "Whether demand under one weather type is stable or volatile."),
            ("Correlation / 相關性",
             "Values from -1 to 1; temperature near 0.63 means warmer days rent more, humidity "
             "near -0.10 means little effect.",
             "Which weather variables are worth tracking daily."),
            ("Hourly curve / 24 小時曲線",
             "Average rentals per hour; the two peaks are the commuting hours. Available only "
             "for hour.csv.",
             "Peak-hour rebalancing at stations."),
        ],
    )
    add_figure(
        document, "two-weather-bar-zh.png",
        "Weather tab: the number above each bar is the average, the percentage below is the "
        "group's share of all rentals.",
        "天氣分組頁籤：柱頂為平均值，柱下百分比為該組佔總租借量的比例。",
    )
    add_figure(
        document, "hourly-curve-en.png",
        "Hourly curve in the English interface: the peaks at 08:00 and 17:00–18:00 are the "
        "commuting hours (hour.csv only).",
        "英文介面的 24 小時曲線：8 時與 17–18 時的雙峰對應通勤時段（僅 hour.csv 提供）。",
    )

    # ---------------------------------------------------------------- 8
    h1(document, "8. Validation messages / 資料檢核訊息")
    table(
        document,
        ["Check / 檢查", "Level / 等級", "What happens / 處理方式"],
        [
            ("Missing date or count column", "Error", "Analysis stops; rename the columns and retry."),
            ("Unparsable date", "Warning", "Those rows are excluded."),
            ("Duplicate date (or date + hour)", "Warning", "The first occurrence is kept."),
            ("Non-numeric or negative count", "Warning", "Those rows are excluded."),
            ("Category code out of domain", "Warning", "The code is blanked; the row stays for other statistics."),
            ("Weather value out of range", "Warning", "The value is blanked."),
            ("count ≠ casual + registered", "Warning", "Reported only; totals are unchanged."),
            ("Date later than today", "Info", "Reported only."),
        ],
    )

    # ---------------------------------------------------------------- 9
    h1(document, "9. Output files / 輸出檔案")
    table(
        document,
        ["File / 檔案", "Content / 內容"],
        [
            ("<name>_report.html", "Standalone report: dataset facts, KPI cards, key findings, "
                                   "seven charts, group tables, validation list."),
            ("group_stats_weathersit.csv", "Weather situation: n, sum, mean, median, std, min, max, share."),
            ("group_stats_season.csv", "Season, same columns."),
            ("group_stats_workingday.csv", "Day type, same columns."),
            ("monthly_trend.csv", "Year, month, number of days, mean and total rentals."),
            ("hourly_profile.csv", "Hour of day, n, mean and total rentals (hourly data only)."),
        ],
    )
    bilingual(
        document,
        "The CSV files are written as UTF-8 with BOM, so Excel shows Traditional Chinese correctly "
        "without an import step.",
        "CSV 以 UTF-8（含 BOM）輸出，Excel 可直接正確顯示繁體中文，無需額外匯入設定。",
    )

    # ---------------------------------------------------------------- 10
    h1(document, "10. Troubleshooting / 常見問題")
    table(
        document,
        ["Symptom / 現象", "Cause and fix / 原因與處理"],
        [
            ("Charts show a matplotlib hint", "matplotlib is missing: pip install matplotlib."),
            ("Chinese characters show as boxes", "No CJK font installed; install Microsoft JhengHei "
                                                "or Noto Sans CJK TC — the app picks it automatically."),
            ("“Missing required column(s)”", "The file has no recognisable date or count column; "
                                             "rename them to dteday / cnt."),
            ("Every category row warns", "The file uses text labels instead of 1–4 codes."),
            ("Window opens but looks empty", "No dataset loaded yet; click Open CSV."),
            ("Export button does nothing", "The save dialog was cancelled; choose a folder and retry."),
        ],
    )

    # ---------------------------------------------------------------- 11
    h1(document, "11. Data source / 資料來源")
    bilingual(
        document,
        "Fanaee-T, H. and Gama, J. (2013) 'Event labeling combining ensemble detectors and background "
        "knowledge', Progress in Artificial Intelligence, pp. 1–15. Springer. "
        "Dataset: UCI Machine Learning Repository, Bike Sharing Dataset, id 275.",
        "Fanaee-T, H. 與 Gama, J.（2013）《Event labeling combining ensemble detectors and background "
        "knowledge》，Progress in Artificial Intelligence，第 1–15 頁，Springer。"
        "資料集：UCI Machine Learning Repository，Bike Sharing Dataset，編號 275。",
    )

    # ---------------------------------------------------------------- appendix
    h1(document, "Appendix A · Program structure / 程式結構")
    table(
        document,
        ["File / 檔案", "Responsibility / 職責"],
        [
            ("main.py", "Entry point; optional dataset argument."),
            ("bike_demand/i18n.py", "Bilingual strings, category labels, CJK font detection."),
            ("bike_demand/loader.py", "CSV reading, column detection, validation, daily aggregation."),
            ("bike_demand/analyzer.py", "Group statistics, monthly trend, correlation, KPI, findings."),
            ("bike_demand/charts.py", "Seven matplotlib figures, returned as Figure objects."),
            ("bike_demand/report.py", "HTML report with embedded charts; CSV export."),
            ("bike_demand/gui.py", "tkinter window, language switching, export dialogs."),
            ("build_single_file.py", "Flattens the package into dist/bike_app_single.py."),
        ],
    )

    h1(document, "Appendix B · Requirement traceability / 需求對照")
    table(
        document,
        ["Requirement / 需求", "Implementation / 實作位置"],
        [
            ("FR1 read daily CSV", "loader.load() — encoding and separator detection"),
            ("FR2 validate data", "loader.load() — Issue list shown in GUI and report"),
            ("FR3 grouped statistics", "analyzer.group_stats() — weather, season, day type"),
            ("FR4 charts", "charts.py — monthly trend plus grouped comparison charts"),
            ("FR5 HTML report", "report.build_html() — single file, charts inlined"),
            ("FR6 operation guide", "this guide, README.md and the in-app Help window"),
            ("NFR1 performance", "731 rows in well under a second; 17 379 rows in about two seconds"),
            ("NFR2 usability", "GUI only, no coding knowledge, one-click language switch"),
            ("NFR3 reliability", "every failure becomes a readable message; the app never crashes"),
            ("NFR4 maintainability", "one module per concern; new factors need one function each"),
            ("NFR5 compatibility", "any CSV with a recognisable date and count column"),
        ],
    )

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    document.save(OUT)
    return OUT


if __name__ == "__main__":
    path = build()
    print(f"written: {path} ({os.path.getsize(path):,} bytes)")
