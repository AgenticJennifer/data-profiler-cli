"""
Phase 3: quality assessment.

Flags problems a structural overview and per-column stats don't surface
on their own: mixed types hiding inside an object column, suspicious
placeholder values (-1, 9999, "N/A" as a literal string), and columns
that are numeric but stored as strings.
"""

import pandas as pd

SUSPICIOUS_PLACEHOLDERS = {"n/a", "na", "null", "none", "-", "--", "unknown", "tbd", "?"}
SUSPICIOUS_NUMERIC_SENTINELS = {-1, -999, 9999, 99999}


def _is_string_like(series: pd.Series) -> bool:
    """True for legacy object dtype AND modern pandas string dtype.
    Newer pandas can infer a native 'str' dtype for text columns instead of
    object — checking only `dtype == object` silently misses those."""
    return series.dtype == object or pd.api.types.is_string_dtype(series)


def _check_mixed_types(series: pd.Series) -> bool:
    if not _is_string_like(series):
        return False
    types_seen = series.dropna().map(type).unique()
    return len(types_seen) > 1


def _check_numeric_stored_as_string(series: pd.Series) -> bool:
    if not _is_string_like(series):
        return False
    clean = series.dropna().astype(str).str.strip()
    if clean.empty:
        return False
    # strip at most one leading minus sign (for negative numbers) and one
    # decimal point, but leave internal dashes alone — stripping every dash
    # turns "2024-01-15" into "20240115", which reads as numeric and produces
    # a false positive on date columns.
    no_leading_minus = clean.str.replace(r"^-", "", regex=True)
    no_decimal = no_leading_minus.str.replace(".", "", regex=False, n=1)
    convertible = no_decimal.str.isnumeric()
    return convertible.mean() > 0.9  # more than 90% look numeric but column wasn't parsed as numeric


def _check_placeholder_strings(series: pd.Series) -> dict:
    if not _is_string_like(series):
        return {"found": False, "values": []}
    clean = series.dropna().astype(str).str.strip().str.lower()
    found = clean[clean.isin(SUSPICIOUS_PLACEHOLDERS)]
    return {"found": len(found) > 0, "count": int(len(found)), "values": sorted(found.unique().tolist())}


def _check_sentinel_values(series: pd.Series) -> dict:
    if not pd.api.types.is_numeric_dtype(series):
        return {"found": False, "values": []}
    clean = series.dropna()
    found_values = sorted(set(clean.unique()) & SUSPICIOUS_NUMERIC_SENTINELS)
    return {"found": len(found_values) > 0, "values": [float(v) for v in found_values]}


def assess_quality(df: pd.DataFrame) -> dict:
    issues = {}
    for col in df.columns:
        series = df[col]
        col_issues = {}

        if _check_mixed_types(series):
            col_issues["mixed_types"] = True

        if _check_numeric_stored_as_string(series):
            col_issues["numeric_stored_as_string"] = True

        placeholder_check = _check_placeholder_strings(series)
        if placeholder_check["found"]:
            col_issues["placeholder_strings"] = placeholder_check

        sentinel_check = _check_sentinel_values(series)
        if sentinel_check["found"]:
            col_issues["suspicious_numeric_sentinels"] = sentinel_check

        if col_issues:
            issues[col] = col_issues

    return {
        "columns_with_issues": issues,
        "total_columns_flagged": len(issues),
        "duplicate_row_count": int(df.duplicated().sum()),
    }
