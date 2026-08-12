"""
PDF report generation.

Builds a shareable, one-file summary of an analysis: KPIs, charts, and
breakdown tables. Reuses visualizer.make_charts so the PDF charts are
generated the same way as the ones shown in the app / saved by the script
-- no separate charting logic to maintain.
"""

import os
import tempfile
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Image,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from .visualizer import make_charts

_KPI_TABLE_STYLE = TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2c3e50")),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f5f5f5")]),
    ("FONTSIZE", (0, 0), (-1, -1), 10),
    ("TOPPADDING", (0, 0), (-1, -1), 6),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
])

_BREAKDOWN_TABLE_STYLE = TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#34495e")),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ("FONTSIZE", (0, 0), (-1, -1), 9),
])

_BREAKDOWNS = [
    ("revenue_by_category", "Revenue by Category"),
    ("revenue_by_region", "Revenue by Region"),
    ("top_products", "Top Products"),
    ("revenue_by_salesperson", "Revenue by Salesperson"),
]


def build_pdf_report(
    results: dict,
    cleaning_report: list,
    source_label: str,
    output_path: str,
) -> str:
    """
    Build a PDF summarizing `results` (as returned by analyzer.run_all)
    and write it to `output_path`. Returns output_path.
    """
    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph("Sales Analysis Report", styles["Title"]))
    story.append(Paragraph(f"Source: {source_label}", styles["Normal"]))
    story.append(Paragraph(f"Generated: {datetime.now():%Y-%m-%d %H:%M}", styles["Normal"]))
    story.append(Spacer(1, 16))

    ov = results["overview"]
    kpi_data = [
        ["Metric", "Value"],
        ["Date range", f"{ov['date_range'][0].date()} to {ov['date_range'][1].date()}"],
        ["Total Revenue", f"${ov['total_revenue']:,.2f}"],
        ["Total Orders", f"{ov['total_orders']:,}"],
        ["Avg Order Value", f"${ov['avg_order_value']:,.2f}"],
    ]
    kpi_table = Table(kpi_data, colWidths=[2.2 * inch, 3 * inch])
    kpi_table.setStyle(_KPI_TABLE_STYLE)
    story.append(kpi_table)
    story.append(Spacer(1, 20))

    with tempfile.TemporaryDirectory() as chart_dir:
        chart_paths = make_charts(results, outdir=chart_dir)
        for path in chart_paths:
            title = os.path.splitext(os.path.basename(path))[0].replace("_", " ").title()
            story.append(Paragraph(title, styles["Heading2"]))
            story.append(Image(path, width=6 * inch, height=3.2 * inch))
            story.append(Spacer(1, 14))

        for key, label in _BREAKDOWNS:
            if key not in results:
                continue
            series = results[key]
            data = [[label, "Revenue"]] + [
                [str(idx), f"${val:,.2f}"] for idx, val in series.head(10).items()
            ]
            table = Table(data, colWidths=[3 * inch, 2 * inch])
            table.setStyle(_BREAKDOWN_TABLE_STYLE)
            story.append(table)
            story.append(Spacer(1, 16))

        if cleaning_report:
            story.append(Paragraph("Data Cleaning Actions", styles["Heading2"]))
            for line in cleaning_report:
                story.append(Paragraph(f"&bull; {line}", styles["Normal"]))

        doc = SimpleDocTemplate(
            output_path, pagesize=letter, topMargin=0.6 * inch, bottomMargin=0.6 * inch
        )
        doc.build(story)

    return output_path
