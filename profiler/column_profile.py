"""
Phase 2: column-level profiling.

For each column: cardinality, distribution shape, and outliers for numeric
columns. This is where you find out a column you assumed was categorical
has 40,000 unique values, or a numeric column has a max value 1000x its
median.
"""

import pandas as pd
import numpy as np


def _numeric_profile(series: pd.Series) -> dict:
    clean = series.dropna()
    if clean.empty:
        return {"empty": True}

    q1, q3 = clean.quantile(0.25), clean.quantile(0.75)
    iqr = q3 - q1
    lower_fence = q1 - 1.5 * iqr
    upper_fence = q3 + 1.5 * iqr
    outliers = clean[(clean < lower_fence) | (clean > upper_fence)]

    return {
        "min": float(clean.min()),
        "max": float(clean.max()),
        "mean": float(clean.mean()),
        "median": float(clean.median()),
        "std": float(clean.std()) if len(clean) > 1 else 0.0,
        "outlier_count": int(len(outliers)),
        "outlier_pct": round(len(outliers) / len(clean) * 100, 2),
    }


def _categorical_profile(series: pd.Series) -> dict:
    clean = series.dropna()
    if clean.empty:
        return {"empty": True}

    value_counts = clean.value_counts()
    top_5 = value_counts.head(5)

    return {
        "unique_count": int(clean.nunique()),
        "unique_ratio": round(clean.nunique() / len(clean), 4),
        "top_values": {str(k): int(v) for k, v in top_5.items()},
        "looks_like_id": clean.nunique() == len(clean) and len(clean) > 1,
    }


def profile_columns(df: pd.DataFrame) -> dict:
    result = {}
    for col in df.columns:
        series = df[col]
        null_pct = round(series.isnull().sum() / len(series) * 100, 2) if len(series) else 0.0
        base = {"dtype": str(series.dtype), "null_pct": null_pct}

        if pd.api.types.is_numeric_dtype(series):
            base["kind"] = "numeric"
            base.update(_numeric_profile(series))
        else:
            base["kind"] = "categorical"
            base.update(_categorical_profile(series))

        result[col] = base

    return result
