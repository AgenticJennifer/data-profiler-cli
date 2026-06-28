import pandas as pd
from profiler.structural import profile_structure


def test_basic_shape():
    df = pd.DataFrame({"a": [1, 2, 3], "b": ["x", "y", "z"]})
    result = profile_structure(df)
    assert result["n_rows"] == 3
    assert result["n_columns"] == 2
    assert result["columns"] == ["a", "b"]


def test_null_counts():
    df = pd.DataFrame({"a": [1, None, 3], "b": [None, None, None]})
    result = profile_structure(df)
    assert result["null_counts"]["a"] == 1
    assert result["null_counts"]["b"] == 3
    assert result["total_nulls"] == 4
    assert result["fully_null_columns"] == ["b"]


def test_duplicate_rows():
    df = pd.DataFrame({"a": [1, 1, 2], "b": ["x", "x", "y"]})
    result = profile_structure(df)
    assert result["duplicate_row_count"] == 1
