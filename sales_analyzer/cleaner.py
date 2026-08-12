"""Data cleaning, driven by the detected column map so it works regardless
of what the original headers were named."""

from typing import Dict, List, Tuple
import pandas as pd


def clean_data(df: pd.DataFrame, column_map: Dict[str, str]) -> Tuple[pd.DataFrame, List[str]]:
    """
    Rename detected columns to their canonical names and clean common issues.

    Returns
    -------
    (cleaned_df, report)
        report is a list of human-readable strings describing what was done,
        so the caller (script, notebook, or future app) can show/log it.
    """
    report: List[str] = []

    # Work on a copy with only the columns we recognized, renamed to canonical names.
    # (We keep unrecognized columns too, just untouched, in case the caller wants them.)
    rename_map = {actual: canonical for canonical, actual in column_map.items()}
    df = df.rename(columns=rename_map).copy()

    # Strip whitespace / normalize casing on text columns
    text_cols = [c for c in ["Region", "Salesperson", "Product", "Category"] if c in df.columns]
    for col in text_cols:
        df[col] = df[col].astype(str).str.strip()
        if col == "Region":
            df[col] = df[col].str.title()

    # Parse dates
    if "Date" in df.columns:
        before_na = df["Date"].isna().sum()
        df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
        after_na = df["Date"].isna().sum()
        if after_na > before_na:
            report.append(
                f"{after_na - before_na} row(s) had a Date value that could not be parsed "
                f"and were set to missing."
            )

    # Fill missing Quantity with the column median (documented, not silent)
    if "Quantity" in df.columns:
        n_missing = df["Quantity"].isna().sum()
        if n_missing:
            median_qty = df["Quantity"].median()
            df["Quantity"] = df["Quantity"].fillna(median_qty)
            report.append(f"Filled {n_missing} missing Quantity value(s) with the median ({median_qty}).")

    # Drop exact duplicate rows
    before = len(df)
    df = df.drop_duplicates()
    if before != len(df):
        report.append(f"Removed {before - len(df)} exact duplicate row(s).")

    # Drop rows still missing a required value after cleaning (can't analyze these)
    required_present = [c for c in ["Date", "TotalSales"] if c in df.columns]
    before = len(df)
    df = df.dropna(subset=required_present)
    if before != len(df):
        report.append(f"Dropped {before - len(df)} row(s) missing a required value after cleaning.")

    return df.reset_index(drop=True), report
