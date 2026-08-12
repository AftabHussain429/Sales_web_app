"""
Analysis functions. Each one only runs if the columns it needs are present
-- so a file with no 'Salesperson' column still gets every other analysis
instead of crashing.
"""

from typing import Dict
import pandas as pd

from .config import OPTIONAL_COLUMNS


def overview(df: pd.DataFrame) -> Dict[str, float]:
    return {
        "total_revenue": float(df["TotalSales"].sum()),
        "total_orders": int(len(df)),
        "avg_order_value": float(df["TotalSales"].mean()),
        "date_range": (df["Date"].min(), df["Date"].max()),
    }


def revenue_by_category(df: pd.DataFrame) -> pd.Series:
    return df.groupby("Category")["TotalSales"].sum().sort_values(ascending=False)


def revenue_by_region(df: pd.DataFrame) -> pd.Series:
    return df.groupby("Region")["TotalSales"].sum().sort_values(ascending=False)


def top_products(df: pd.DataFrame, n: int = 5) -> pd.Series:
    return df.groupby("Product")["TotalSales"].sum().sort_values(ascending=False).head(n)


def revenue_by_salesperson(df: pd.DataFrame) -> pd.Series:
    return df.groupby("Salesperson")["TotalSales"].sum().sort_values(ascending=False)


def monthly_trend(df: pd.DataFrame) -> pd.Series:
    return df.set_index("Date").resample("ME")["TotalSales"].sum()


# Maps each optional feature name (from config.OPTIONAL_COLUMNS values) to the
# function that computes it. `run_all` uses this to skip analyses whose
# required column wasn't found, without every caller needing to know that logic.
_FEATURE_FUNCS = {
    "revenue_by_category": revenue_by_category,
    "revenue_by_region": revenue_by_region,
    "top_products": top_products,
    "revenue_by_salesperson": revenue_by_salesperson,
}


def run_all(df: pd.DataFrame, column_map: Dict[str, str]) -> Dict[str, object]:
    """Run overview + monthly trend (always) plus every optional analysis
    whose required column was detected in the source file."""
    results: Dict[str, object] = {"overview": overview(df)}

    if "Date" in df.columns:
        results["monthly_trend"] = monthly_trend(df)

    for canonical, feature_name in OPTIONAL_COLUMNS.items():
        if canonical in df.columns:
            results[feature_name] = _FEATURE_FUNCS[feature_name](df)

    return results
