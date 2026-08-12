"""Loading raw data from disk."""

import os
import pandas as pd

from .exceptions import UnsupportedFileTypeError, EmptyDataError


def load_data(path: str) -> pd.DataFrame:
    """
    Load a sales file into a DataFrame. Supports .csv, .xlsx, .xls.

    Raises
    ------
    FileNotFoundError
        If the path doesn't exist.
    UnsupportedFileTypeError
        If the extension isn't csv/xlsx/xls.
    EmptyDataError
        If the file loads but has zero rows.
    """
    if not os.path.exists(path):
        raise FileNotFoundError(f"No file found at: {path}")

    ext = os.path.splitext(path)[1].lower()
    if ext == ".csv":
        df = pd.read_csv(path)
    elif ext in (".xlsx", ".xls"):
        df = pd.read_excel(path)
    else:
        raise UnsupportedFileTypeError(
            f"Unsupported file type '{ext}'. Please provide a .csv, .xlsx, or .xls file."
        )

    if df.empty:
        raise EmptyDataError(f"'{path}' loaded successfully but contains no rows.")

    return df
