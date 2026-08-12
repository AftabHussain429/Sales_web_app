"""
Column auto-detection and validation.

This is the piece that lets the analyzer accept "any sales-shaped file"
instead of one exact schema: it matches whatever headers the input file
actually has against the alias lists in config.py, and tells you clearly
if something required is missing -- including a "did you mean...?"
suggestion, the way Access flags an unrecognized field name.
"""

import difflib
from typing import Dict, List

from .config import COLUMN_ALIASES, REQUIRED_COLUMNS
from .exceptions import MissingColumnError


def _normalize(name: str) -> str:
    """Lowercase and strip spaces/underscores so 'Total Sales' == 'total_sales'."""
    return str(name).strip().lower().replace(" ", "").replace("_", "")


def detect_columns(df) -> Dict[str, str]:
    """
    Figure out which actual column in `df` corresponds to each canonical
    field we care about (Date, TotalSales, Region, etc).

    Returns
    -------
    dict mapping canonical_name -> actual_column_name_in_df
    (only includes canonical fields that were actually found)
    """
    normalized_actual = {_normalize(col): col for col in df.columns}
    detected = {}

    for canonical, aliases in COLUMN_ALIASES.items():
        # exact/alias match first
        for alias in aliases:
            if alias in normalized_actual:
                detected[canonical] = normalized_actual[alias]
                break

    return detected


def validate_schema(df, column_map: Dict[str, str]) -> None:
    """
    Confirm all REQUIRED_COLUMNS were detected. Raises MissingColumnError
    with a helpful message (including close-match suggestions from the
    file's actual headers) if not.
    """
    missing: List[str] = [c for c in REQUIRED_COLUMNS if c not in column_map]

    if not missing:
        return

    actual_columns = list(df.columns)
    lines = ["Could not find required column(s) in the input file:"]
    for canonical in missing:
        aliases = COLUMN_ALIASES.get(canonical, [])
        suggestion = difflib.get_close_matches(canonical, actual_columns, n=1)
        hint = f" (did you mean '{suggestion[0]}'?)" if suggestion else ""
        lines.append(
            f"  - '{canonical}' (also accepted: {', '.join(aliases)}){hint}"
        )
    lines.append(f"Columns found in file: {actual_columns}")

    raise MissingColumnError("\n".join(lines))
