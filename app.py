"""
Sales Analyzer -- Streamlit App (Phase 4)

Upload a sales CSV/Excel file (or use the bundled sample) and get an
interactive report: KPIs, filters, charts, and a downloadable filtered
dataset. All the actual logic (loading, column detection, cleaning,
analysis) lives in the sales_analyzer package from Phase 3 -- this file
is purely the UI layer on top of it.

Run with:
    streamlit run app.py
"""

import os
import tempfile

import pandas as pd
import streamlit as st

from sales_analyzer import SalesAnalyzer
from sales_analyzer.analyzer import run_all
from sales_analyzer.exceptions import SalesAnalyzerError
from sales_analyzer.report import build_pdf_report

st.set_page_config(page_title="Sales Analyzer", page_icon="📊", layout="wide")

st.title("📊 Sales Data Analyzer")
st.caption(
    "Upload a sales CSV or Excel file. Column names don't need to match "
    "exactly — the app recognizes common aliases (e.g. 'Revenue' or "
    "'Total' both work as the sales-amount column)."
)

# ---------------------------------------------------------
# INPUT: uploaded file, or fall back to bundled sample
# ---------------------------------------------------------
with st.sidebar:
    st.header("1. Data")
    uploaded = st.file_uploader("Upload CSV or Excel", type=["csv", "xlsx", "xls"])
    use_sample = st.checkbox("Use bundled sample dataset instead", value=uploaded is None)

if uploaded is not None and not use_sample:
    file_bytes = uploaded.getvalue()
    suffix = os.path.splitext(uploaded.name)[1]
    source_label = uploaded.name
elif use_sample:
    sample_path = os.path.join(os.path.dirname(__file__), "sample_data", "sales_data.csv")
    with open(sample_path, "rb") as f:
        file_bytes = f.read()
    suffix = ".csv"
    source_label = "bundled sample dataset"
else:
    st.info("Upload a file in the sidebar, or check 'Use bundled sample dataset' to try it out.")
    st.stop()


# ---------------------------------------------------------
# LOAD + VALIDATE + CLEAN (via the Phase 3 module), CACHED
# ---------------------------------------------------------
# Cached on the file's actual bytes + extension: re-running a filter, or
# re-selecting the same file, reuses this result instead of re-reading and
# re-cleaning the file from scratch every time a widget changes.
@st.cache_data(show_spinner="Loading and cleaning data...")
def load_and_clean(file_bytes: bytes, suffix: str):
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
    try:
        tmp.write(file_bytes)
        tmp.close()
        sa = SalesAnalyzer(tmp.name)
        return sa.df, sa.column_map, sa.cleaning_report
    finally:
        os.unlink(tmp.name)


try:
    df, column_map, cleaning_report = load_and_clean(file_bytes, suffix)
except SalesAnalyzerError as e:
    st.error(f"Couldn't process this file:\n\n{e}")
    st.stop()
except Exception as e:
    st.error(f"Unexpected error reading the file: {e}")
    st.stop()

st.success(f"Loaded {len(df):,} rows from {source_label}.")

if cleaning_report:
    with st.expander("🧹 Data cleaning actions taken"):
        for line in cleaning_report:
            st.write(f"- {line}")

# ---------------------------------------------------------
# FILTERS (sidebar) -- operate on the cleaned df
# ---------------------------------------------------------
with st.sidebar:
    st.header("2. Filters")

    min_date, max_date = df["Date"].min().date(), df["Date"].max().date()
    date_range = st.date_input(
        "Date range", value=(min_date, max_date), min_value=min_date, max_value=max_date
    )

    region_choice = None
    if "Region" in df.columns:
        region_choice = st.selectbox("Region", ["All"] + sorted(df["Region"].unique().tolist()))

    category_choice = None
    if "Category" in df.columns:
        category_choice = st.selectbox("Category", ["All"] + sorted(df["Category"].unique().tolist()))

filtered = df.copy()
if isinstance(date_range, tuple) and len(date_range) == 2:
    start, end = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])
    filtered = filtered[(filtered["Date"] >= start) & (filtered["Date"] <= end)]
if region_choice and region_choice != "All":
    filtered = filtered[filtered["Region"] == region_choice]
if category_choice and category_choice != "All":
    filtered = filtered[filtered["Category"] == category_choice]

if filtered.empty:
    st.warning("No rows match the current filters. Try widening the date range or selections.")
    st.stop()

# Re-run analysis on the filtered slice (cheap: just groupbys on a DataFrame already in memory)
results = run_all(filtered, column_map)

# ---------------------------------------------------------
# KPI ROW
# ---------------------------------------------------------
ov = results["overview"]
c1, c2, c3 = st.columns(3)
c1.metric("Total Revenue", f"${ov['total_revenue']:,.2f}")
c2.metric("Total Orders", f"{ov['total_orders']:,}")
c3.metric("Avg Order Value", f"${ov['avg_order_value']:,.2f}")

st.divider()

# ---------------------------------------------------------
# CHARTS -- only rendered if the underlying data is available
# (this is the payoff of Phase 3's "skip what's missing" design)
# ---------------------------------------------------------
if "monthly_trend" in results:
    st.subheader("Monthly Revenue Trend")
    st.line_chart(results["monthly_trend"])

col_a, col_b = st.columns(2)
if "revenue_by_category" in results:
    with col_a:
        st.subheader("Revenue by Category")
        st.bar_chart(results["revenue_by_category"])
if "revenue_by_region" in results:
    with col_b:
        st.subheader("Revenue by Region")
        st.bar_chart(results["revenue_by_region"])

col_c, col_d = st.columns(2)
if "top_products" in results:
    with col_c:
        st.subheader("Top Products")
        st.bar_chart(results["top_products"])
if "revenue_by_salesperson" in results:
    with col_d:
        st.subheader("Revenue by Salesperson")
        st.bar_chart(results["revenue_by_salesperson"])

st.divider()

# ---------------------------------------------------------
# DATA TABLE + DOWNLOAD
# ---------------------------------------------------------
with st.expander(f"View filtered data ({len(filtered):,} rows)"):
    st.dataframe(filtered, use_container_width=True)

csv_col, pdf_col = st.columns(2)

with csv_col:
    csv_bytes = filtered.to_csv(index=False).encode("utf-8")
    st.download_button(
        "⬇️ Download filtered data as CSV",
        data=csv_bytes,
        file_name="filtered_sales_data.csv",
        mime="text/csv",
    )

with pdf_col:
    # Building the PDF (rendering charts to images, laying out the doc) is
    # too slow to redo on every rerun, so it only happens when the button
    # is clicked -- not automatically whenever a filter changes.
    if st.button("📄 Generate PDF report"):
        with st.spinner("Building PDF report..."):
            pdf_path = os.path.join(tempfile.gettempdir(), "sales_report.pdf")
            build_pdf_report(results, cleaning_report, source_label, pdf_path)
            with open(pdf_path, "rb") as f:
                pdf_bytes = f.read()
        st.download_button(
            "⬇️ Download PDF report",
            data=pdf_bytes,
            file_name="sales_report.pdf",
            mime="application/pdf",
        )
