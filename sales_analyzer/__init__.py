"""
sales_analyzer
==============

A small reusable library for analyzing "sales-shaped" CSV/Excel files.

Basic usage
-----------
    from sales_analyzer import SalesAnalyzer

    sa = SalesAnalyzer("sales_data.csv")
    sa.analyze()
    sa.print_report()
    sa.plot_all("charts")

It auto-detects columns by common alias names (see config.py), cleans
common data issues, and only runs the analyses whose required columns
were actually found -- so it isn't locked to one exact file schema.
"""

from .loader import load_data
from .schema import detect_columns, validate_schema
from .cleaner import clean_data
from .analyzer import run_all
from .visualizer import make_charts
from .exceptions import (
    SalesAnalyzerError,
    MissingColumnError,
    UnsupportedFileTypeError,
    EmptyDataError,
)

__all__ = [
    "SalesAnalyzer",
    "SalesAnalyzerError",
    "MissingColumnError",
    "UnsupportedFileTypeError",
    "EmptyDataError",
]


class SalesAnalyzer:
    """High-level entry point: load -> validate -> clean -> analyze -> report/plot."""

    def __init__(self, path: str):
        self.path = path
        self.raw_df = load_data(path)
        self.column_map = detect_columns(self.raw_df)
        validate_schema(self.raw_df, self.column_map)
        self.df, self.cleaning_report = clean_data(self.raw_df, self.column_map)
        self.results = None

    def analyze(self) -> dict:
        """Run all available analyses and store/return the results dict."""
        self.results = run_all(self.df, self.column_map)
        return self.results

    def print_report(self) -> None:
        if self.results is None:
            self.analyze()

        ov = self.results["overview"]
        print("=" * 50)
        print("SALES ANALYSIS REPORT")
        print("=" * 50)
        print(f"File:               {self.path}")
        print(f"Date range:         {ov['date_range'][0].date()} to {ov['date_range'][1].date()}")
        print(f"Total Revenue:      ${ov['total_revenue']:,.2f}")
        print(f"Total Orders:       {ov['total_orders']:,}")
        print(f"Avg Order Value:    ${ov['avg_order_value']:,.2f}")

        for key, label in [
            ("revenue_by_category", "Revenue by Category"),
            ("revenue_by_region", "Revenue by Region"),
            ("top_products", "Top Products"),
            ("revenue_by_salesperson", "Revenue by Salesperson"),
        ]:
            if key in self.results:
                print(f"\n{label}:")
                print(self.results[key].to_string())

        if self.cleaning_report:
            print("\nCleaning actions taken:")
            for line in self.cleaning_report:
                print(f"  - {line}")
        print("=" * 50)

    def plot_all(self, outdir: str = "charts") -> list:
        if self.results is None:
            self.analyze()
        return make_charts(self.results, outdir=outdir)
