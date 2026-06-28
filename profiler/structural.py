"""
Phase 1: structural overview.

Answers the first questions anyone has about a dataset: how big is it,
what types are in it, how much memory does it take, where are the gaps.
"""

import pandas as pd


def profile_structure(df: pd.DataFrame) -> dict:
    null_counts = df.isnull().sum()
    return {
        "n_rows": int(len(df)),
        "n_columns": int(len(df.columns)),
        "columns": list(df.columns),
        "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
        "memory_usage_bytes": int(df.memory_usage(deep=True).sum()),
        "null_counts": {col: int(count) for col, count in null_counts.items()},
        "total_nulls": int(null_counts.sum()),
        "fully_null_columns": [col for col, count in null_counts.items() if count == len(df)],
        "duplicate_row_count": int(df.duplicated().sum()),
    }
