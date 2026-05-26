"""Workbook loading, profiling, and data-model detection."""

from __future__ import annotations

import logging
import re
import warnings
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import openpyxl
import pandas as pd
import streamlit as st

LOGGER = logging.getLogger(__name__)


@dataclass(frozen=True)
class SheetProfile:
    name: str
    rows: int
    columns: int
    detected_header_row: int
    column_names: list[str]
    dtypes: dict[str, str]
    missing_values: dict[str, int]
    duplicate_rows: int
    date_columns: list[str]
    numeric_columns: list[str]
    categorical_columns: list[str]
    formula_count: int
    formulas_sample: list[dict[str, str]]
    purpose: str


def setup_logging(log_path: Path) -> None:
    log_path.parent.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        filename=log_path,
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s - %(message)s",
    )


def normalize_column_name(column: Any) -> str:
    value = str(column).strip()
    value = re.sub(r"\s+", " ", value)
    return value if value else "Unnamed"


def infer_sheet_purpose(name: str, columns: list[str]) -> str:
    text = f"{name} {' '.join(columns)}".lower()
    if "maintenance_id" in text or "plan_date" in text:
        return "Maintenance transaction fact table"
    if "schedule" in text or "fmdate" in text:
        return "Maintenance schedule planning table"
    if "eqipment_id" in text or "equipment_name" in text:
        return "Equipment master dimension"
    if "manufacturer" in text:
        return "Manufacturer lookup dimension"
    if "maintenance checks" in text:
        return "Maintenance checklist library"
    if "plant" in text or "projectname" in text:
        return "Plant metadata"
    return "Workbook support or reference sheet"


def detect_header_row(ws: openpyxl.worksheet.worksheet.Worksheet, scan_rows: int = 20) -> int:
    best_row = 1
    best_score = -1
    for row_idx, row in enumerate(
        ws.iter_rows(min_row=1, max_row=min(scan_rows, ws.max_row), values_only=True),
        start=1,
    ):
        values = [v for v in row if v is not None and str(v).strip()]
        text_values = [v for v in values if isinstance(v, str)]
        score = len(values) + len(text_values)
        if score > best_score:
            best_row = row_idx
            best_score = score
    return best_row


def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    df = df.dropna(how="all").dropna(axis=1, how="all").copy()
    df.columns = [normalize_column_name(c) for c in df.columns]
    for col in df.select_dtypes(include="object").columns:
        df[col] = df[col].apply(lambda x: x.strip() if isinstance(x, str) else x)
        col_name = str(col).lower()
        should_try_date = any(token in col_name for token in ("date", "day", "month", "year", "time"))
        if not should_try_date:
            continue
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            parsed = pd.to_datetime(df[col], errors="coerce")
        if parsed.notna().sum() >= max(3, int(len(df) * 0.55)):
            df[col] = parsed
    return df


def profile_dataframe(
    name: str,
    df: pd.DataFrame,
    header_row: int,
    formula_count: int,
    formulas_sample: list[dict[str, str]],
) -> SheetProfile:
    date_cols = [
        c
        for c in df.columns
        if pd.api.types.is_datetime64_any_dtype(df[c])
        or any(token in c.lower() for token in ("date", "day", "month", "year", "time"))
    ]
    numeric_cols = list(df.select_dtypes(include="number").columns)
    categorical_cols = [c for c in df.columns if c not in numeric_cols]
    return SheetProfile(
        name=name,
        rows=int(len(df)),
        columns=int(len(df.columns)),
        detected_header_row=header_row,
        column_names=list(df.columns),
        dtypes={str(c): str(t) for c, t in df.dtypes.items()},
        missing_values={str(k): int(v) for k, v in df.isna().sum().items()},
        duplicate_rows=int(df.duplicated().sum()) if len(df) else 0,
        date_columns=date_cols,
        numeric_columns=numeric_cols,
        categorical_columns=categorical_cols,
        formula_count=formula_count,
        formulas_sample=formulas_sample,
        purpose=infer_sheet_purpose(name, list(df.columns)),
    )


def detect_relationships(dataframes: dict[str, pd.DataFrame]) -> dict[str, list[str]]:
    usage: dict[str, list[str]] = {}
    for sheet, df in dataframes.items():
        for col in df.columns:
            key = str(col).strip().lower()
            if key and not key.startswith("unnamed"):
                usage.setdefault(key, []).append(sheet)
    return {k: v for k, v in usage.items() if len(set(v)) > 1}


def _dashboard_columns(column: str) -> bool:
    name = normalize_column_name(column)
    fixed = {
        "Maintenance_ID",
        "Eqipment_ID",
        "Asset_Type",
        "Location",
        "Equipment_Name",
        "Equipment_Type",
        "Sub_Group",
        "Quantity",
        "UOM",
        "Maint_Freq",
        "Maint_Cycle",
        "SDFlag",
        "Plan_Date",
        "Actual_Date(1)",
    }
    lowered = name.lower()
    dynamic = any(token in lowered for token in ("actual", "status", "state", "complete", "closure", "progress", "percent"))
    return name in fixed or dynamic


def load_dashboard_model(path: str, modified_time: float, cache_dir: str) -> dict[str, Any]:
    """Load only dashboard-required transaction data, with a disk cache."""
    workbook_path = Path(path)
    if not workbook_path.exists():
        raise FileNotFoundError(f"Workbook not found: {workbook_path}")

    cache_path = Path(cache_dir)
    cache_path.mkdir(parents=True, exist_ok=True)
    fingerprint = f"{workbook_path.stem}_{workbook_path.stat().st_size}_{int(modified_time)}"
    parquet_path = cache_path / f"{fingerprint}.parquet"
    meta_path = cache_path / f"{fingerprint}.txt"

    if parquet_path.exists() and meta_path.exists():
        fact_sheet = meta_path.read_text(encoding="utf-8").strip()
        fact = pd.read_parquet(parquet_path)
        LOGGER.info("Loaded dashboard cache: %s", parquet_path)
        return {
            "path": str(workbook_path),
            "modified_time": modified_time,
            "sheet_names": [fact_sheet],
            "dataframes": {fact_sheet: fact},
        }

    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        excel = pd.ExcelFile(workbook_path, engine="openpyxl", engine_kwargs={"read_only": True, "data_only": True})
    fact_sheet = next(
        (
            sheet
            for sheet in excel.sheet_names
            if "maintenancedata" in sheet.lower() or "filtered maintenance data" in sheet.lower()
        ),
        None,
    )
    if fact_sheet is None:
        excel.close()
        raise ValueError("Could not locate a maintenance activity data sheet.")

    LOGGER.info("Fast loading dashboard sheet: %s / %s", workbook_path, fact_sheet)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        fact = pd.read_excel(excel, sheet_name=fact_sheet, usecols=_dashboard_columns)
    excel.close()
    fact = clean_dataframe(fact)
    fact.to_parquet(parquet_path, index=False)
    meta_path.write_text(fact_sheet, encoding="utf-8")
    return {
        "path": str(workbook_path),
        "modified_time": modified_time,
        "sheet_names": [fact_sheet],
        "dataframes": {fact_sheet: fact},
    }


@st.cache_data(show_spinner=False)
def load_workbook_model(path: str, modified_time: float | None = None) -> dict[str, Any]:
    workbook_path = Path(path)
    if not workbook_path.exists():
        raise FileNotFoundError(f"Workbook not found: {workbook_path}")

    LOGGER.info("Loading workbook: %s", workbook_path)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        wb = openpyxl.load_workbook(workbook_path, data_only=False, read_only=False)
    dataframes: dict[str, pd.DataFrame] = {}
    profiles: dict[str, SheetProfile] = {}

    for ws in wb.worksheets:
        header_row = detect_header_row(ws)

        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", UserWarning)
                df = pd.read_excel(workbook_path, sheet_name=ws.title, header=header_row - 1, engine="openpyxl")
            df = clean_dataframe(df)
        except Exception as exc:
            LOGGER.exception("Failed reading sheet %s", ws.title)
            df = pd.DataFrame({"Read Error": [str(exc)]})

        dataframes[ws.title] = df

    wb.close()
    return {
        "path": str(workbook_path),
        "modified_time": modified_time or workbook_path.stat().st_mtime,
        "sheet_names": list(dataframes.keys()),
        "dataframes": dataframes,
    }


def pick_fact_sheet(dataframes: dict[str, pd.DataFrame]) -> str:
    preferred = [
        s
        for s, df in dataframes.items()
        if {"Maintenance_ID", "Plan_Date"}.issubset(set(df.columns))
    ]
    if preferred:
        return preferred[0]
    return max(dataframes, key=lambda name: len(dataframes[name]))


def build_maintenance_model(dataframes: dict[str, pd.DataFrame]) -> pd.DataFrame:
    fact_name = pick_fact_sheet(dataframes)
    fact = dataframes[fact_name].copy()
    fact["Source_Sheet"] = fact_name

    if "Eqipment_ID" in fact.columns:
        for sheet, df in dataframes.items():
            if sheet == fact_name or "Eqipment_ID" not in df.columns:
                continue
            dim_cols = [
                c
                for c in df.columns
                if c in {"Eqipment_ID", "Manufacturer", "Model_No", "Life_Years"}
            ]
            if len(dim_cols) > 1:
                dim = df[dim_cols].drop_duplicates("Eqipment_ID")
                fact = fact.merge(dim, on="Eqipment_ID", how="left", suffixes=("", "_master"))
                break

    return fact
