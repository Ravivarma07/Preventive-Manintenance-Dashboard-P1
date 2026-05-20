from __future__ import annotations

import base64
import os
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils.analytics import completion_status, detect_completion_columns, detect_planned_date_column
from utils.data_loader import build_maintenance_model, load_workbook_model, pick_fact_sheet, setup_logging
from utils.reporting import dataframe_to_csv_bytes, pdf_report_bytes, workbook_export_bytes
from utils.styling import inject_css

APP_DIR = Path(__file__).resolve().parent
DEFAULT_WORKBOOK = Path(
    r"C:\Users\Ravi.varma\OneDrive - ArcelorMittal\Trinity - Solar\Application\PREVENTIVE MAINTENANCE\CY2026\PV - Plot 01\pdbSolapPV01-V2.xlsx"
)
LOCAL_WORKBOOK = APP_DIR / "pdbSolapPV01-V2.xlsx"
FALLBACK_WORKBOOK = APP_DIR.parent / "maintenance_analytics_export.xlsx"
PLOT_CONFIG = {"displaylogo": False, "responsive": True}

st.set_page_config(
    page_title="Preventive Maintenance Dashboard",
    layout="wide",
    initial_sidebar_state="expanded",
)
setup_logging(APP_DIR / "logs" / "dashboard.log")


def resolve_workbook_path(uploaded_file) -> Path:
    if uploaded_file is not None:
        uploaded_path = APP_DIR / uploaded_file.name
        uploaded_path.write_bytes(uploaded_file.getbuffer())
        return uploaded_path
    env_path = os.environ.get("DASHBOARD_WORKBOOK")
    if env_path and Path(env_path).exists():
        return Path(env_path)
    if LOCAL_WORKBOOK.exists():
        return LOCAL_WORKBOOK
    return DEFAULT_WORKBOOK


def chart_template(theme: str) -> str:
    return "plotly_dark" if theme == "Dark" else "plotly_white"


def polish_chart(fig: go.Figure, theme: str, height: int = 360) -> go.Figure:
    dark = theme == "Dark"
    fig.update_layout(
        template=chart_template(theme),
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#f8fafc" if dark else "#111827", family="Segoe UI, Arial"),
        margin=dict(l=20, r=20, t=42, b=20),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    return fig


def choose_actual_date_column(df: pd.DataFrame) -> str | None:
    candidates = detect_completion_columns(df)["actual_dates"]
    if not candidates:
        return None
    return max(candidates, key=lambda col: pd.to_datetime(df[col], errors="coerce").notna().sum())


def add_activity_status(df: pd.DataFrame) -> tuple[pd.DataFrame, str | None, str | None]:
    view = df.copy()
    plan_col = detect_planned_date_column(view)
    actual_col = choose_actual_date_column(view)
    completed = completion_status(view)

    if plan_col:
        plan_dates = pd.to_datetime(view[plan_col], errors="coerce")
    else:
        plan_dates = pd.Series(pd.NaT, index=view.index)

    if actual_col:
        actual_dates = pd.to_datetime(view[actual_col], errors="coerce")
    else:
        actual_dates = pd.Series(pd.NaT, index=view.index)

    done_with_delay = completed & actual_dates.notna() & plan_dates.notna() & actual_dates.gt(plan_dates)
    overdue_open = ~completed & plan_dates.notna() & plan_dates.lt(pd.Timestamp.today().normalize())

    view["Completed_Flag"] = completed
    view["Done_With_Delay"] = done_with_delay
    view["Overdue_Open"] = overdue_open
    view["Remaining_Flag"] = ~completed
    view["Plan_Period"] = plan_dates.dt.to_period("M")
    view["Plan_Month"] = plan_dates.dt.strftime("%b %Y")
    view["Status"] = np.where(completed, "Completed", "Remaining")
    view["Delay_Status"] = np.select(
        [done_with_delay, completed, overdue_open],
        ["Done with Delay", "Done On Time", "Open and Delayed"],
        default="Open and On Track",
    )
    return view, plan_col, actual_col


def add_quantity_measure(df: pd.DataFrame) -> pd.DataFrame:
    view = df.copy()
    if "Quantity" in view.columns:
        quantity = pd.to_numeric(view["Quantity"], errors="coerce")
        view["Dashboard_Quantity"] = quantity.fillna(1).clip(lower=0)
    else:
        view["Dashboard_Quantity"] = 1.0
    return view


def fmt_qty(value: float) -> str:
    number = abs(int(round(float(value or 0))))
    digits = str(number)
    if len(digits) > 3:
        last_three = digits[-3:]
        rest = digits[:-3]
        pairs = []
        while len(rest) > 2:
            pairs.insert(0, rest[-2:])
            rest = rest[:-2]
        if rest:
            pairs.insert(0, rest)
        formatted = ",".join(pairs + [last_three])
    else:
        formatted = digits
    return f"-{formatted}" if float(value or 0) < 0 else formatted


def strip_qty(value: float, dash_zero: bool = False) -> str:
    if dash_zero and round(float(value or 0)) == 0:
        return "-"
    return fmt_qty(value)


def image_data_uri(path: Path) -> str | None:
    if not path.exists():
        return None
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/png;base64,{encoded}"


def build_monthly_summary(df: pd.DataFrame) -> pd.DataFrame:
    valid = df.dropna(subset=["Plan_Period"]).copy()
    if valid.empty:
        return pd.DataFrame()
    valid = add_quantity_measure(valid)
    valid["_Completed_Quantity"] = np.where(valid["Completed_Flag"], valid["Dashboard_Quantity"], 0)
    valid["_Delay_Quantity"] = np.where(valid["Done_With_Delay"], valid["Dashboard_Quantity"], 0)
    valid["_Overdue_Quantity"] = np.where(valid["Overdue_Open"], valid["Dashboard_Quantity"], 0)
    monthly = (
        valid.groupby("Plan_Period")
        .agg(
            Planned=("Dashboard_Quantity", "sum"),
            Completed=("_Completed_Quantity", "sum"),
            Done_With_Delay=("_Delay_Quantity", "sum"),
            Overdue=("_Overdue_Quantity", "sum"),
        )
        .reset_index()
        .sort_values("Plan_Period")
    )
    monthly["Remaining"] = monthly["Planned"] - monthly["Completed"]
    monthly["Not_Yet_Due"] = (monthly["Remaining"] - monthly["Overdue"]).clip(lower=0)
    monthly["period"] = monthly["Plan_Period"].dt.to_timestamp()
    monthly["Month"] = monthly["period"].dt.strftime("%b %Y")
    monthly["Completion %"] = np.where(monthly["Planned"] > 0, monthly["Completed"] / monthly["Planned"] * 100, 0)
    monthly["Delay Done %"] = np.where(
        monthly["Completed"] > 0,
        monthly["Done_With_Delay"] / monthly["Completed"] * 100,
        0,
    )
    monthly["MoM Completion pp"] = monthly["Completion %"].diff().fillna(0)
    return monthly


def selected_month_rows(df: pd.DataFrame, period: pd.Period) -> pd.DataFrame:
    return df[df["Plan_Period"].eq(period)].copy()


def selected_month_metrics(monthly: pd.DataFrame, period: pd.Period) -> dict[str, float]:
    row = monthly[monthly["Plan_Period"].eq(period)]
    if row.empty:
        return {
            "Planned": 0,
            "Completed": 0,
            "Remaining": 0,
            "Done_With_Delay": 0,
            "Overdue": 0,
            "Not_Yet_Due": 0,
            "Completion %": 0.0,
        }
    return row.iloc[0].to_dict()


def top_summary_strip(metrics: dict[str, float]) -> None:
    st.markdown(
        f"""
        <div class="pm-strip">
            <div class="pm-strip-item total"><span>Total</span><b>{strip_qty(metrics["Planned"])}</b></div>
            <div class="pm-strip-item done"><span>Done</span><b>{strip_qty(metrics["Completed"])}</b></div>
            <div class="pm-strip-item delay"><span>Done.Delay</span><b>{strip_qty(metrics["Done_With_Delay"], True)}</b></div>
            <div class="pm-strip-item overdue"><span>Overdue</span><b>{strip_qty(metrics["Overdue"], True)}</b></div>
            <div class="pm-strip-item due"><span>Not yet due</span><b>{strip_qty(metrics["Not_Yet_Due"])}</b></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def completion_gauge(value: float, month_label: str, theme: str) -> go.Figure:
    value = float(np.clip(value, 0, 100))
    segments = 12
    active = int(np.ceil(value / 100 * segments))
    theta = np.linspace(210, -30, segments)
    palette = [
        "#ff6b1a",
        "#ff7b13",
        "#ff9911",
        "#ffc20f",
        "#f6e21d",
        "#d7f51f",
        "#a8f51f",
        "#70f21f",
        "#36df28",
        "#263234",
        "#263234",
        "#263234",
    ]
    colors = [palette[i] if i < active else "#252b2d" for i in range(segments)]

    fig = go.Figure()
    fig.add_trace(
        go.Barpolar(
            r=[0.45] * segments,
            base=[0.72] * segments,
            theta=theta,
            width=[15] * segments,
            marker=dict(color=colors, line=dict(color="#080b08", width=3)),
            opacity=1,
            hovertemplate=f"{month_label}<br>Completion: {value:.0f}%<extra></extra>",
            showlegend=False,
        )
    )
    fig.add_trace(
        go.Scatterpolar(
            r=[0],
            theta=[90],
            mode="markers",
            marker=dict(size=86, color="#050705", line=dict(color="#101810", width=4)),
            hoverinfo="skip",
            showlegend=False,
        )
    )
    fig.add_annotation(
        x=0.5,
        y=0.39,
        text="<span style='color:#9dff25;font-size:36px'>⚡</span>",
        showarrow=False,
    )
    fig.add_annotation(
        x=0.5,
        y=0.18,
        text=f"<b>{value:.0f}%</b>",
        showarrow=False,
        font=dict(size=24, color="#a8f51f"),
    )
    fig.add_annotation(
        x=0.5,
        y=0.06,
        text=month_label,
        showarrow=False,
        font=dict(size=13, color="#d7d6c7"),
    )
    fig.update_layout(
        polar=dict(
            sector=[210, -30],
            radialaxis=dict(visible=False, range=[0, 1.28]),
            angularaxis=dict(visible=False),
            bgcolor="rgba(0,0,0,0)",
        ),
        title="Completion",
    )
    return polish_chart(fig, theme, 330)


def status_bar(metrics: dict[str, float], theme: str) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=["Planned", "Done", "Done.Delay", "Overdue", "Not yet due"],
            y=[
                metrics["Planned"],
                metrics["Completed"],
                metrics["Done_With_Delay"],
                metrics["Overdue"],
                metrics["Not_Yet_Due"],
            ],
            marker_color=["#d8c98c", "#2fa75e", "#c99a2e", "#8e2727", "#9aa3a8"],
            text=[
                fmt_qty(metrics["Planned"]),
                fmt_qty(metrics["Completed"]),
                fmt_qty(metrics["Done_With_Delay"]),
                fmt_qty(metrics["Overdue"]),
                fmt_qty(metrics["Not_Yet_Due"]),
            ],
            textposition="outside",
        )
    )
    fig.update_layout(title="Selected Month Quantity Status", yaxis_title="Quantity")
    return polish_chart(fig, theme, 330)


def monthly_trend(monthly: pd.DataFrame, theme: str) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Bar(x=monthly["period"], y=monthly["Planned"], name="Planned", marker_color="#d8c98c"))
    fig.add_trace(go.Bar(x=monthly["period"], y=monthly["Completed"], name="Done", marker_color="#2fa75e"))
    fig.add_trace(go.Scatter(x=monthly["period"], y=monthly["Remaining"], name="Pending", mode="lines+markers", line=dict(color="#c99a2e", width=4)))
    fig.update_layout(title="Month-wise Planned, Completed, and Remaining Quantity", barmode="group", yaxis_title="Quantity")
    return polish_chart(fig, theme, 390)


def completion_trend(monthly: pd.DataFrame, theme: str) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=monthly["period"], y=monthly["Completion %"], name="Completion %", mode="lines+markers", line=dict(color="#d5a520", width=4)))
    fig.add_trace(go.Scatter(x=monthly["period"], y=monthly["Delay Done %"], name="Done.Delay %", mode="lines+markers", line=dict(color="#8e2727", width=3)))
    fig.update_layout(title="Completion and Delayed Completion Trend", yaxis=dict(ticksuffix="%", range=[0, 100]))
    return polish_chart(fig, theme, 390)


def filter_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    filtered = df.copy()
    with st.sidebar.expander("Filters", expanded=True):
        for col, label in [
            ("Asset_Type", "Asset"),
            ("Equipment_Type", "Equipment Type"),
            ("Maint_Freq", "Frequency"),
            ("Location", "Location"),
            ("Status", "Status"),
            ("Delay_Status", "Delay Status"),
        ]:
            if col in filtered.columns and filtered[col].nunique(dropna=True) <= 250:
                options = sorted([str(v) for v in filtered[col].dropna().unique()])
                selected = st.multiselect(label, options, default=options)
                if selected:
                    filtered = filtered[filtered[col].astype(str).isin(selected)]
    return filtered


def activity_group_columns(month_df: pd.DataFrame) -> list[str]:
    for col in ["Maintenance Checks", "Maintenance_Checks", "Activity", "Activity_Type", "Task", "Check"]:
        if col in month_df.columns:
            return [col]
    if {"Equipment_Type", "Maint_Freq"}.issubset(month_df.columns):
        return ["Equipment_Type", "Maint_Freq"]
    if "Equipment_Type" in month_df.columns:
        return ["Equipment_Type"]
    if "Maint_Freq" in month_df.columns:
        return ["Maint_Freq"]
    return ["Status"]


def build_activity_summary(month_df: pd.DataFrame) -> pd.DataFrame:
    if month_df.empty:
        return pd.DataFrame(columns=["Activity", "UOM", "Planned Quantity", "Completed Quantity", "Pending Quantity"])

    work = add_quantity_measure(month_df)
    group_cols = activity_group_columns(work)
    work["_Activity"] = work[group_cols].fillna("Unspecified").astype(str).agg(" - ".join, axis=1)
    planned = work.groupby("_Activity")["Dashboard_Quantity"].sum()
    completed = work[work["Completed_Flag"]].groupby("_Activity")["Dashboard_Quantity"].sum()
    delayed = work[work["Done_With_Delay"]].groupby("_Activity")["Dashboard_Quantity"].sum()

    summary = planned.rename("Planned Quantity").reset_index().rename(columns={"_Activity": "Activity"})
    summary["Completed Quantity"] = summary["Activity"].map(completed).fillna(0)
    summary["Pending Quantity"] = summary["Planned Quantity"] - summary["Completed Quantity"]
    summary["Done with Delay Quantity"] = summary["Activity"].map(delayed).fillna(0)
    summary["Completion %"] = np.where(
        summary["Planned Quantity"] > 0,
        summary["Completed Quantity"] / summary["Planned Quantity"] * 100,
        0,
    ).round(1)
    if "UOM" in work.columns:
        uom = work.groupby("_Activity")["UOM"].agg(lambda s: ", ".join(sorted({str(v) for v in s.dropna().unique()})))
        summary["UOM"] = summary["Activity"].map(uom).fillna("")
        ordered_cols = [
            "Activity",
            "UOM",
            "Planned Quantity",
            "Completed Quantity",
            "Pending Quantity",
            "Done with Delay Quantity",
            "Completion %",
        ]
        summary = summary[ordered_cols]
    quantity_cols = [
        "Planned Quantity",
        "Completed Quantity",
        "Pending Quantity",
        "Done with Delay Quantity",
    ]
    for col in quantity_cols:
        if col in summary.columns:
            summary[col] = summary[col].round(0).astype("int64")
    return summary.sort_values(["Pending Quantity", "Planned Quantity"], ascending=[False, False]).reset_index(drop=True)


def render_activity_summary(month_df: pd.DataFrame) -> pd.DataFrame:
    st.subheader("Selected Month Activity Summary")
    summary = build_activity_summary(month_df)
    search = st.text_input("Search activity types", placeholder="Search SCB, inverter, transformer, cable...")
    view = summary.copy()
    if search:
        mask = view["Activity"].astype(str).str.contains(search, case=False, na=False)
        view = view[mask]

    st.caption("Summary values are grouped by activity type and calculated as the sum of Quantity. Individual equipment-level rows are intentionally hidden.")
    st.dataframe(
        view.style.format(
            {
                "Planned Quantity": "{:,.0f}",
                "Completed Quantity": "{:,.0f}",
                "Pending Quantity": "{:,.0f}",
                "Done with Delay Quantity": "{:,.0f}",
                "Completion %": "{:.1f}%",
            }
        ),
        use_container_width=True,
        height=430,
    )

    c1, c2 = st.columns(2)
    c1.download_button("Download Activity Summary CSV", dataframe_to_csv_bytes(view), "selected_month_activity_summary.csv", "text/csv")
    c2.download_button("Download Activity Summary Excel", workbook_export_bytes({"Activity Summary": view}), "selected_month_activity_summary.xlsx")
    return summary


def render_report_downloads(activity_summary: pd.DataFrame, monthly: pd.DataFrame, metrics: dict[str, float], month_label: str) -> None:
    st.subheader("Exports")
    insights = [
        ("Selected Month", f"{month_label}: {fmt_qty(metrics['Planned'])} planned quantity, {fmt_qty(metrics['Completed'])} completed quantity, {fmt_qty(metrics['Remaining'])} pending quantity."),
        ("Delayed Completion", f"{fmt_qty(metrics['Done_With_Delay'])} quantity was completed after its planned date."),
    ]
    pdf_metrics = {
        "planned_quantity": float(metrics["Planned"]),
        "completed_quantity": float(metrics["Completed"]),
        "pending_quantity": float(metrics["Remaining"]),
        "done_with_delay_quantity": float(metrics["Done_With_Delay"]),
        "overdue_quantity": float(metrics["Overdue"]),
        "not_yet_due_quantity": float(metrics["Not_Yet_Due"]),
        "completion_percentage": float(metrics["Completion %"]),
    }
    exports = {
        "Selected Month Summary": activity_summary,
        "Monthly Summary": monthly,
    }
    c1, c2, c3 = st.columns(3)
    c1.download_button("Executive PDF", pdf_report_bytes("Preventive Maintenance Dashboard", pdf_metrics, insights), "preventive_maintenance_report.pdf", "application/pdf")
    c2.download_button("Excel Pack", workbook_export_bytes(exports), "preventive_maintenance_dashboard.xlsx")
    c3.download_button("Monthly Summary CSV", dataframe_to_csv_bytes(monthly), "monthly_summary.csv", "text/csv")


def main() -> None:
    with st.sidebar:
        st.title("Preventive Maintenance")
        theme = st.radio("Theme", ["Dark", "Light"], horizontal=True)
        uploaded = st.file_uploader("Workbook", type=["xlsx", "xlsm", "xls"])
        if st.button("Refresh workbook"):
            load_workbook_model.clear()

    hero_uri = image_data_uri(APP_DIR / "assets" / "renewable_background.png")
    st.markdown(inject_css(theme, hero_uri), unsafe_allow_html=True)
    st.markdown(
        """
        <div class="hero">
            <div class="turbine turbine-main">
                <div class="mast"></div>
                <div class="rotor"><div class="blade b1"></div><div class="blade b2"></div><div class="blade b3"></div></div>
                <div class="hub"></div>
            </div>
            <div class="turbine turbine-left">
                <div class="mast"></div>
                <div class="rotor"><div class="blade b1"></div><div class="blade b2"></div><div class="blade b3"></div></div>
                <div class="hub"></div>
            </div>
            <div class="hero-content">
                <h1>Preventive Maintenance Dashboard</h1>
                <p>Monthly planned, completed, remaining, and delayed-completion performance from the maintenance workbook.</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    try:
        workbook_path = resolve_workbook_path(uploaded)
        try:
            model = load_workbook_model(str(workbook_path), workbook_path.stat().st_mtime)
        except PermissionError:
            if FALLBACK_WORKBOOK.exists() and workbook_path != FALLBACK_WORKBOOK:
                st.warning(
                    "The original workbook is currently locked by Excel/OneDrive, so the dashboard is using the latest local analytics export. "
                    "Close the workbook or upload it from the sidebar to use the source file directly."
                )
                model = load_workbook_model(str(FALLBACK_WORKBOOK), FALLBACK_WORKBOOK.stat().st_mtime)
            else:
                raise
        fact_sheet = pick_fact_sheet(model["dataframes"])
        base_df = build_maintenance_model(model["dataframes"])
        activity_df, plan_col, actual_col = add_activity_status(base_df)
        filtered_df = filter_dataframe(activity_df)
        monthly = build_monthly_summary(filtered_df)
    except Exception as exc:
        st.error(f"Unable to load workbook: {exc}")
        st.stop()

    if not plan_col or monthly.empty:
        st.error("No usable planned date column was found in the workbook.")
        st.stop()

    updated = pd.to_datetime(model["modified_time"], unit="s").strftime("%d %b %Y %H:%M")
    st.caption(f"Workbook: {Path(model['path']).name} | Primary sheet: {fact_sheet} | Planned date: {plan_col} | Actual date: {actual_col or 'Not detected'} | Last updated: {updated}")

    month_labels = monthly["Month"].tolist()
    selected_label = st.selectbox("Select Month", month_labels, index=len(month_labels) - 1)
    selected_period = monthly.loc[monthly["Month"].eq(selected_label), "Plan_Period"].iloc[0]
    metrics = selected_month_metrics(monthly, selected_period)
    month_df = selected_month_rows(filtered_df, selected_period)

    top_summary_strip(metrics)

    left, right = st.columns([1, 1])
    with left:
        st.plotly_chart(
            completion_gauge(metrics["Completion %"], selected_label, theme),
            use_container_width=True,
            config=PLOT_CONFIG,
            key=f"completion_gauge_{selected_label}_{metrics['Completion %']:.2f}",
        )
    with right:
        st.plotly_chart(status_bar(metrics, theme), use_container_width=True, config=PLOT_CONFIG)

    trend_left, trend_right = st.columns(2)
    with trend_left:
        st.plotly_chart(monthly_trend(monthly, theme), use_container_width=True, config=PLOT_CONFIG)
    with trend_right:
        st.plotly_chart(completion_trend(monthly, theme), use_container_width=True, config=PLOT_CONFIG)

    activity_summary = render_activity_summary(month_df)
    render_report_downloads(activity_summary, monthly, metrics, selected_label)


if __name__ == "__main__":
    main()
