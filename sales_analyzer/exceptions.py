"""
Custom exceptions.

Using specific exception types (instead of letting raw KeyErrors or
generic Exceptions bubble up) means calling code -- and later, a Streamlit
app in Phase 4 -- can catch these and show the user a friendly message
instead of a stack trace. This is the Python equivalent of an Access
validation rule with a custom error message.
"""


class SalesAnalyzerError(Exception):
    """Base class for all errors raised by this package."""


class MissingColumnError(SalesAnalyzerError):
    """Raised when a required column can't be found or guessed in the input file."""


class UnsupportedFileTypeError(SalesAnalyzerError):
    """Raised when the input file isn't a CSV or Excel file."""


class EmptyDataError(SalesAnalyzerError):
    """Raised when the loaded file has no usable rows."""
