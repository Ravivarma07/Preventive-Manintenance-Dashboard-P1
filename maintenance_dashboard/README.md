# Preventive Maintenance Dashboard

This Streamlit application turns a preventive maintenance Excel workbook into a focused single-page monthly performance dashboard.

## What It Does

- Loads the maintenance transaction sheet and detects its planning, actual-date, and actual-quantity fields.
- Calculates planned quantity from `Quantity` and completed quantity from summed `Actual_Sub_Qty` submissions, retaining partial and unattended quantities as pending.
- Calculates month-wise pending quantity, done-with-delay quantity, overdue quantity, completion percentage, and month-over-month trends.
- Provides a month dropdown, KPI cards, completion gauge, status chart, monthly trend charts, selected-month activity summary counts, and Excel/CSV/PDF exports.
- The selected-month table is aggregated by activity type and sums `Quantity`; it does not show individual equipment rows.
- Supports dark and light themes, responsive layouts, interactive filtering, cached loading, and workbook refresh.

## Workbook Detected

The app is configured for:

`pdbSolapPV01-V2.xlsx`

For local use, the app will use `pdbSolapPV01-V2.xlsx` if it exists beside `app.py`, or a file specified in the `DASHBOARD_WORKBOOK` environment variable. For cloud use, upload the workbook in the sidebar. Workbook files are excluded from Git because they may contain operational data.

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

## Publish For Mobile Access

This Python dashboard is hosted with Streamlit Community Cloud using GitHub as its code source; it cannot run as a GitHub Pages site.

1. Push this project to a GitHub repository without committing `.xlsx` files, cache files, or logs.
2. Open [Streamlit Community Cloud](https://share.streamlit.io/) and sign in with GitHub.
3. Choose **Create app** and select the GitHub repository and branch.
4. Set the app file path to `maintenance_dashboard/app.py`.
5. Deploy, open the generated `*.streamlit.app` address on mobile, and upload the required workbook from the sidebar.

The deployed app processes the uploaded workbook in its temporary runtime storage. Do not place operational workbooks in a public GitHub repository.

## Project Structure

```text
maintenance_dashboard/
  .streamlit/
    config.toml
  .gitignore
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
- The app caches workbook loading for performance and keys the cache to workbook modified time so updates are picked up quickly.
- Logs are written to `logs/dashboard.log`.
