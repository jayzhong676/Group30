# Group30 - Bike-Sharing Demand Analysis System

A desktop application for exploring bike-sharing rental demand. It reads CSV files, checks data quality, compares demand by weather, season and day type, and exports charts and statistics. The application supports English and Traditional Chinese.

## Download and run the Windows application

**The Windows executable does not require a separate Python installation.**

1. Open the [Group30 repository](https://github.com/jayzhong676/Group30).
2. Find **Releases** on the right of the repository page and open the latest release, or use the [download page](https://github.com/jayzhong676/Group30/releases/latest).
3. Expand **Assets** if the file list is collapsed.
4. Click **`bike-demand-system-windows.exe`**. This is the Windows application. The **Source code (zip)** and **Source code (tar.gz)** downloads contain project files rather than the executable.
5. Wait for the download to finish. The file is approximately **297 MiB (312 MB)**. In Chrome or Edge on Windows, press **Ctrl + J** to check download progress.
6. Click **Show in folder**, then double-click `bike-demand-system-windows.exe` to launch the application.
7. If the interface opens in Traditional Chinese, click **English** in the application toolbar.

[Download the Windows application directly](https://github.com/jayzhong676/Group30/releases/download/v1.0.0/bike-demand-system-windows.exe)

The executable is for Windows. On other operating systems, use the Python source version with Python, tkinter and the required libraries installed.

## Download a sample dataset

The application needs a CSV file to display results. Download one of the supplied examples:

- [day.csv - daily rental data](https://raw.githubusercontent.com/jayzhong676/Group30/main/data/day.csv): 731 daily records.
- [hour.csv - hourly rental data](https://raw.githubusercontent.com/jayzhong676/Group30/main/data/hour.csv): 17,379 hourly records.

If a CSV opens as text in your browser, press **Ctrl + S**, keep the `.csv` extension and save the file. Alternatively, open the repository's [data folder](data/), select a CSV and click **Download raw file**.

## Use the application

1. Launch the Windows executable or the Python source version.
2. Click **Open CSV** and select a CSV file saved on your computer.
3. Review the **Data validation** panel for missing fields, duplicate records and invalid values.
4. Explore the tabs for monthly trends, weather, season, day type, weather spread, correlation, hourly curves and group details.
5. Click **Export HTML report** to save a report with charts and analysis. Charts are embedded, so the report can be shared as one HTML file.
6. Click **Export statistics CSV** to save the statistics tables.

Use `hour.csv` to view the hourly curve. The other analysis tabs work with both daily and hourly input; hourly records are aggregated to daily totals where needed.

Further instructions are available through the application's **Help** button and in the [operation guide](docs/Operation%20Guide.docx).

## Run from Python source

Install Python with tkinter support and Git, then open a terminal:

```powershell
git clone https://github.com/jayzhong676/Group30.git
cd Group30
python -m pip install -r requirements.txt
python main.py
```

To open a sample dataset at startup:

```powershell
python main.py data/day.csv
```

The project also includes a single-file Python edition:

```powershell
python dist/bike_app_single.py data/day.csv
```

If you use GitHub's **Code > Download ZIP**, extract the archive first. Run these commands from the extracted folder containing `main.py` and `requirements.txt`.

## Features

- CSV loading with encoding, delimiter and column-name detection.
- Validation of missing columns, invalid dates, duplicate records, negative rental counts and invalid category codes.
- Demand statistics by weather, season and working-day status.
- Monthly trends, hourly profiles, charts and correlation analysis.
- Standalone HTML reports and statistics CSV exports.
- English and Traditional Chinese interface options.

The CSV must include recognizable date and rental-count fields. In the supplied files, these are `dteday` and `cnt`. Weather, season and day-type comparisons use `weathersit`, `season` and `workingday`.

## Project structure

```text
Group30/
|-- main.py                     Application entry point
|-- bike_demand/                GUI, loading, analysis, charts and reports
|-- data/                       Sample daily and hourly CSV files
|-- dist/bike_app_single.py     Single-file Python edition
|-- docs/                       Operation guide, example report and screenshots
|-- tests/run_checks.py         Project self-checks
|-- tools/build_guide.py        Operation-guide build script
|-- build_single_file.py        Single-file edition build script
|-- requirements.txt           Python dependencies
`-- README.md
```

Run the project self-checks after installing the dependencies:

```powershell
python tests/run_checks.py
```

## Troubleshooting

| Problem | What to check |
| --- | --- |
| Cannot find the application | Open the [release page](https://github.com/jayzhong676/Group30/releases/latest), expand **Assets** and select `bike-demand-system-windows.exe`. |
| Download fails or stops | Open the release page in Chrome or Edge and retry. Check your connection and disk space. Press **Ctrl + J** to read the browser's specific error. |
| Downloaded source files instead of the app | Select the `.exe` under **Assets**, or follow the Python source instructions above. |
| App window opens without charts | Click **Open CSV** and load a dataset. |
| Hourly curve is empty | Load `hour.csv` or another compatible dataset containing hourly records. |
| Missing required columns | Check for date and rental-count columns, such as `dteday` and `cnt`. |
| Python reports missing packages | Run `python -m pip install -r requirements.txt` from the project folder. |
| Chinese text appears as boxes | Install a font supporting Traditional Chinese, such as Microsoft JhengHei. |

## Sample data citation

The original sample files in `data/` come from the [UCI Bike Sharing Dataset](https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset), covering Capital Bikeshare in Washington, D.C., during 2011-2012.

Fanaee-T, H. and Gama, J. (2013). *Event labeling combining ensemble detectors and background knowledge*. Progress in Artificial Intelligence, 2, 113-127.
