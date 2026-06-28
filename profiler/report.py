"""
Stitches structural overview, column profiling, and quality assessment
into one JSON report. schema_doc.render_markdown() turns this into the
human-readable version.
"""

import pandas as pd

from .structural import profile_structure
from .column_profile import profile_columns
from .quality import assess_quality


def build_report(df: pd.DataFrame, source_name: str = "dataset") -> dict:
    return {
        "source_name": source_name,
        "structural": profile_structure(df),
        "columns": profile_columns(df),
        "quality": assess_quality(df),
    }
