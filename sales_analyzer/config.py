"""
Column configuration for the sales analyzer.

Real-world files never use the exact same header names ("TotalSales" vs
"Total" vs "Revenue" vs "line_total"). Instead of forcing every input file
to match one exact schema, we define the columns we actually NEED
(canonical names) and a list of common aliases for each one. `schema.py`
uses this to auto-detect which column in the user's file corresponds to
which canonical field.

If you plug in a file with a wildly different naming convention, just add
the header it uses to the relevant alias list below -- no code changes
needed anywhere else.
"""

# canonical_name -> list of header spellings we should recognize
# (all matching is done case-insensitively and ignoring spaces/underscores)
COLUMN_ALIASES = {
    "Date": ["date", "orderdate", "order_date", "transactiondate", "saledate"],
    "Product": ["product", "productname", "item", "itemname", "sku"],
    "Category": ["category", "cat", "productcategory"],
    "Quantity": ["quantity", "qty", "units", "unitssold"],
    "UnitPrice": ["unitprice", "price", "unit_price", "priceper unit"],
    "TotalSales": ["totalsales", "total", "revenue", "sales", "amount", "linetotal", "total_amount"],
    "Region": ["region", "area", "territory"],
    "Salesperson": ["salesperson", "rep", "employee", "seller", "agent"],
}

# Columns the analyzer cannot function without. Everything else is optional --
# if it's missing, the relevant analysis is just skipped rather than crashing.
REQUIRED_COLUMNS = ["Date", "TotalSales"]

# Columns that unlock specific analyses when present (canonical_name -> feature)
OPTIONAL_COLUMNS = {
    "Category": "revenue_by_category",
    "Region": "revenue_by_region",
    "Product": "top_products",
    "Salesperson": "revenue_by_salesperson",
}
