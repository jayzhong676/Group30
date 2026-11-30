"""HTML report and CSV export.

The report is a single self-contained file: charts are embedded as base64 PNGs,
so it can be e-mailed or submitted without any extra folders.
"""

from __future__ import annotations

import base64
import html
import os
from datetime import datetime

import pandas as pd

from .analyzer import group_stats, hourly_table, key_findings, kpis, month_table
from .charts import HAS_MPL, to_png_bytes
from .i18n import t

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
