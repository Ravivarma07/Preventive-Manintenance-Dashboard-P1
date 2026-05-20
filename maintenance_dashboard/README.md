# Preventive Maintenance Dashboard

This Streamlit application turns the preventive maintenance Excel workbook into a focused single-page monthly performance dashboard.

## What It Does

- Profiles every workbook sheet, including headers, data types, formulas, missing values, duplicates, date fields, numeric measures, and shared relationship columns.
- Builds a maintenance data model around the transaction table and equipment master.
- Calculates month-wise planned quantity, completed quantity, pending quantity, done-with-delay quantity, completion percentage, delayed-completion percentage, and month-over-month trends from the workbook `Quantity` field.
- Provides a month dropdown, KPI cards, completion gauge, status chart, monthly trend charts, selected-month activity summary counts, and Excel/CSV/PDF exports.
- The selected-month table is aggregated by activity type and sums `Quantity`; it does not show individual equipment rows.
- Supports dark and light themes, responsive layouts, interactive filtering, cached loading, and workbook refresh.

## Workbook Detected

The app is configured for:

`pdbSolapPV01-V2.xlsx`

It will first use the workbook beside `app.py`, then the `DASHBOARD_WORKBOOK` environment variable, then the original absolute path used during setup. You can also upload a workbook in the sidebar.

## Run

```powershell
cd "c:\Users\Ravi.varma\OneDrive - ArcelorMittal\Ai\maintenance_dashboard"
python setup_and_run.py
```

The launcher installs missing Python libraries automatically and starts Streamlit on `http://localhost:8501`.

Manual run:

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Project Structure

```text
maintenance_dashboard/
  app.py
  setup_and_run.py
  requirements.txt
  README.md
  assets/
  logs/
  utils/
    analytics.py
    data_loader.py
    reporting.py
    styling.py
```

## Notes

- The source workbook uses `Eqipment_ID` spelling; the dashboard preserves that original column name so relationships remain accurate.
- The app caches workbook loading for performance and keys the cache to the workbook modified time so updates are picked up quickly.
- Logs are written to `logs/dashboard.log`.
