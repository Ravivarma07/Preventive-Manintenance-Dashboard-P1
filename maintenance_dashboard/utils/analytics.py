"""Analytics calculations for the maintenance dashboard."""

from __future__ import annotations

import numpy as np
import pandas as pd

COMPLETED_TERMS = {
    "completed",
    "complete",
    "closed",
    "done",
    "finished",
    "100%",
    "100",
    "yes",
    "y",
    "true",
}


def detect_planned_date_column(df: pd.DataFrame) -> str | None:
    candidates = [
        c
        for c in df.columns
        if any(token in c.lower() for token in ("plan", "planned", "schedule", "fmdate", "target", "due"))
        and any(token in c.lower() for token in ("date", "day", "month", "time"))
    ]
    candidates.extend([c for c in df.columns if "date" in c.lower()])
    for col in dict.fromkeys(candidates):
        parsed = pd.to_datetime(df[col], errors="coerce")
        if parsed.notna().sum() >= max(3, int(len(df) * 0.2)):
            return col
    return None


def detect_completion_columns(df: pd.DataFrame) -> dict[str, list[str]]:
    actual_dates = [
        c
        for c in df.columns
        if "actual" in c.lower() and any(token in c.lower() for token in ("date", "day", "time"))
    ]
    status_cols = [
        c
        for c in df.columns
        if any(token in c.lower() for token in ("status", "state", "stage", "complete", "closure", "progress", "percent", "%"))
        and "sdflag" not in c.lower()
    ]
    return {"actual_dates": actual_dates, "status": status_cols}


def completion_status(df: pd.DataFrame) -> pd.Series:
    detected = detect_completion_columns(df)
    completed = pd.Series(False, index=df.index)
    for col in detected["actual_dates"]:
        completed = completed | pd.to_datetime(df[col], errors="coerce").notna()
    for col in detected["status"]:
        values = df[col]
        numeric = pd.to_numeric(values, errors="coerce")
        completed = completed | numeric.ge(100).fillna(False)
        completed = completed | values.astype(str).str.strip().str.lower().isin(COMPLETED_TERMS)
    return completed


def metric_pack(df: pd.DataFrame) -> dict[str, float]:
    completed = completion_status(df)
    overdue = pd.Series(False, index=df.index)
    plan_col = detect_planned_date_column(df)
    if plan_col:
        today = pd.Timestamp.today().normalize()
        overdue = pd.to_datetime(df[plan_col], errors="coerce").lt(today) & ~completed

    shutdown_rate = 0.0
    if "SDFlag" in df.columns and len(df):
        shutdown_rate = df["SDFlag"].astype(str).str.lower().eq("yes").mean() * 100

    return {
        "total_records": float(len(df)),
        "completion_rate": float(completed.mean() * 100 if len(df) else 0),
        "open_items": float((~completed).sum()),
        "overdue_items": float(overdue.sum()),
        "shutdown_rate": float(shutdown_rate),
        "unique_equipment": float(df["Eqipment_ID"].nunique() if "Eqipment_ID" in df.columns else 0),
    }


def monthly_performance(df: pd.DataFrame, date_col: str | None = None) -> pd.DataFrame:
    date_col = date_col or detect_planned_date_column(df)
    if not date_col or date_col not in df.columns:
        return pd.DataFrame()
    tmp = df.copy()
    tmp[date_col] = pd.to_datetime(tmp[date_col], errors="coerce")
    tmp = tmp.dropna(subset=[date_col])
    if tmp.empty:
        return pd.DataFrame()
    tmp["period"] = tmp[date_col].dt.to_period("M").dt.to_timestamp()
    tmp["_completed"] = completion_status(tmp)
    grouped = tmp.groupby("period").agg(
        Planned=("period", "size"),
        Completed=("_completed", "sum"),
    ).reset_index()
    grouped["Completed"] = grouped["Completed"].astype(int)
    grouped["Balance"] = grouped["Planned"] - grouped["Completed"]
    grouped["Completion %"] = np.where(grouped["Planned"] > 0, grouped["Completed"] / grouped["Planned"] * 100, 0)
    grouped["Delay %"] = np.where(grouped["Planned"] > 0, grouped["Balance"] / grouped["Planned"] * 100, 0)
    grouped["MoM Planned %"] = grouped["Planned"].pct_change().replace([np.inf, -np.inf], np.nan) * 100
    grouped["MoM Completion pp"] = grouped["Completion %"].diff()
    grouped["Cumulative Planned"] = grouped["Planned"].cumsum()
    grouped["Cumulative Completed"] = grouped["Completed"].cumsum()
    grouped["Rolling Planned"] = grouped["Planned"].rolling(3, min_periods=1).mean()
    return grouped


def time_series(df: pd.DataFrame, date_col: str | None = None) -> pd.DataFrame:
    ts = monthly_performance(df, date_col)
    if ts.empty:
        return ts
    return ts.rename(columns={"Completion %": "Completion Rate"})


def selected_month_frame(df: pd.DataFrame, selected_month: pd.Timestamp | None, date_col: str | None = None) -> pd.DataFrame:
    date_col = date_col or detect_planned_date_column(df)
    if selected_month is None or not date_col or date_col not in df.columns:
        return df.copy()
    tmp = df.copy()
    dates = pd.to_datetime(tmp[date_col], errors="coerce")
    period = pd.Timestamp(selected_month).to_period("M")
    return tmp[dates.dt.to_period("M") == period].copy()


def detect_anomalies(series: pd.Series, threshold: float = 2.5) -> pd.Series:
    values = pd.to_numeric(series, errors="coerce")
    if values.dropna().std(ddof=0) == 0 or values.dropna().empty:
        return pd.Series(False, index=series.index)
    z_score = (values - values.mean()) / values.std(ddof=0)
    return z_score.abs() >= threshold


def forecast_next_periods(ts: pd.DataFrame, periods: int = 6) -> pd.DataFrame:
    if ts.empty or len(ts) < 2 or "period" not in ts.columns or "Planned" not in ts.columns:
        return pd.DataFrame()
    x = np.arange(len(ts))
    y = ts["Planned"].astype(float).to_numpy()
    coef = np.polyfit(x, y, 1)
    future_x = np.arange(len(ts), len(ts) + periods)
    future_dates = pd.date_range(ts["period"].max() + pd.offsets.MonthBegin(1), periods=periods, freq="MS")
    forecast = np.maximum(0, np.polyval(coef, future_x))
    return pd.DataFrame({"period": future_dates, "Forecast Planned": forecast.round(0).astype(int)})


def forecast_completion_month(ts: pd.DataFrame) -> str:
    if ts.empty or "Cumulative Planned" not in ts.columns or "Cumulative Completed" not in ts.columns:
        return "Not enough monthly data to estimate a completion date."
    remaining = float(ts["Cumulative Planned"].max() - ts["Cumulative Completed"].max())
    if remaining <= 0:
        return "All currently planned activities are marked complete."
    recent = ts["Completed"].tail(3).mean()
    if recent <= 0:
        return "Completion velocity is currently zero, so the finish date cannot be projected."
    months = int(np.ceil(remaining / recent))
    finish = pd.Timestamp(ts["period"].max()) + pd.offsets.MonthBegin(months)
    return f"At the recent completion velocity, the open backlog projects to finish around {finish:%B %Y}."


def narrative_insights(df: pd.DataFrame, selected_month: pd.Timestamp | None = None) -> list[tuple[str, str]]:
    metrics = metric_pack(df)
    monthly = monthly_performance(df)
    insights: list[tuple[str, str]] = []
    if metrics["completion_rate"] < 70:
        insights.append(("Execution risk", f"Completion is {metrics['completion_rate']:.1f}%, which needs management attention."))
    else:
        insights.append(("Execution health", f"Completion is {metrics['completion_rate']:.1f}%, indicating healthy progress."))

    if metrics["overdue_items"] > 0:
        insights.append(("Overdue maintenance", f"{int(metrics['overdue_items'])} planned activities are overdue and still open."))

    if "Equipment_Type" in df.columns:
        top_type = df["Equipment_Type"].value_counts(dropna=True).head(1)
        if not top_type.empty:
            insights.append(("Top workload driver", f"{top_type.index[0]} contributes the largest workload with {int(top_type.iloc[0])} records."))

    if "Maint_Freq" in df.columns:
        freq = df["Maint_Freq"].value_counts(dropna=True).head(1)
        if not freq.empty:
            insights.append(("Dominant cadence", f"{freq.index[0]} maintenance is the most common cycle in the workbook."))

    if selected_month is not None and not monthly.empty:
        row = monthly[monthly["period"] == pd.Timestamp(selected_month)]
        if not row.empty:
            r = row.iloc[0]
            insights.append(
                (
                    "Selected month",
                    f"{pd.Timestamp(selected_month):%B %Y}: {int(r['Planned'])} planned, "
                    f"{int(r['Completed'])} completed, {int(r['Balance'])} balance, "
                    f"{r['Completion %']:.1f}% completion.",
                )
            )

    projection = forecast_completion_month(monthly)
    insights.append(("Projected finish", projection))

    return insights


def scorecard(metrics: dict[str, float]) -> int:
    score = 100
    score -= min(35, int(metrics["overdue_items"] / max(metrics["total_records"], 1) * 100))
    score -= max(0, int((85 - metrics["completion_rate"]) * 0.55))
    score -= max(0, int((metrics["shutdown_rate"] - 30) * 0.15))
    return max(0, min(100, score))
