"""tkinter desktop interface.

Layout: a slim header with the actions, a left panel with dataset facts,
validation findings and KPI cards, and a notebook with one tab per chart plus a
group-details table.  Every visible string goes through :mod:`i18n`, so the
language button retranslates the whole window in place.
"""

from __future__ import annotations

import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from .analyzer import group_stats, kpis
from .charts import HAS_MPL, build_all
from .loader import Dataset, describe, load
from .report import build_html, export_csv
from .i18n import get_lang, other_lang, set_lang, t, tk_font_family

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
