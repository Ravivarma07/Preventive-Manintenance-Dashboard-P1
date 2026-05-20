"""Export helpers for dashboard reports."""

from __future__ import annotations

from io import BytesIO

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def dataframe_to_csv_bytes(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode("utf-8")


def workbook_export_bytes(sheets: dict[str, pd.DataFrame]) -> bytes:
    output = BytesIO()
    with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
        for name, df in sheets.items():
            safe_name = name[:31].replace("/", "-").replace("\\", "-")
            df.to_excel(writer, sheet_name=safe_name, index=False)
            worksheet = writer.sheets[safe_name]
            for idx, column in enumerate(df.columns):
                width = min(max(len(str(column)) + 3, 12), 38)
                worksheet.set_column(idx, idx, width)
    return output.getvalue()


def pdf_report_bytes(title: str, metrics: dict[str, float], insights: list[tuple[str, str]]) -> bytes:
    output = BytesIO()
    doc = SimpleDocTemplate(output, pagesize=landscape(A4), rightMargin=32, leftMargin=32, topMargin=28, bottomMargin=28)
    styles = getSampleStyleSheet()
    story = [Paragraph(title, styles["Title"]), Spacer(1, 14)]

    rows = [["Metric", "Value"]]
    for key, value in metrics.items():
        label = key.replace("_", " ").title()
        formatted = f"{value:,.1f}" if isinstance(value, float) else str(value)
        rows.append([label, formatted])
    table = Table(rows, hAlign="LEFT")
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f172a")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#cbd5e1")),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
                ("PADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )
    story.extend([table, Spacer(1, 16), Paragraph("Executive Insights", styles["Heading2"])])
    for heading, text in insights:
        story.append(Paragraph(f"<b>{heading}:</b> {text}", styles["BodyText"]))
        story.append(Spacer(1, 7))
    doc.build(story)
    return output.getvalue()
