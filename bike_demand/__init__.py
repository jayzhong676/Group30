"""Bike-sharing demand analysis system.

Modules
-------
i18n      bilingual text resources and font detection
loader    CSV reading, column detection, validation, daily aggregation
analyzer  group statistics, monthly trend, correlation, KPI
charts    matplotlib figures shared by the GUI and the report
report    standalone HTML report and CSV export
gui       tkinter desktop application
"""

__version__ = "1.0.0"
__all__ = ["i18n", "loader", "analyzer", "charts", "report", "gui"]
