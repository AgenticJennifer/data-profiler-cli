import pandas as pd
from profiler.column_profile import profile_columns


def test_numeric_column_profile():
    df = pd.DataFrame({"score": [10, 20, 30, 40, 50]})
    result = profile_columns(df)["score"]
    assert result["kind"] == "numeric"
    assert result["min"] == 10
    assert result["max"] == 50
    assert result["mean"] == 30


def test_categorical_column_profile():
    df = pd.DataFrame({"country": ["US", "US", "CA", "UK"]})
    result = profile_columns(df)["country"]
    assert result["kind"] == "categorical"
    assert result["unique_count"] == 3
    assert result["top_values"]["US"] == 2


def test_outlier_detection():
    df = pd.DataFrame({"x": [1, 2, 3, 4, 5, 1000]})
    result = profile_columns(df)["x"]
    assert result["outlier_count"] >= 1


def test_id_like_column_flagged():
    df = pd.DataFrame({"id": ["a1", "a2", "a3", "a4"]})
    result = profile_columns(df)["id"]
    assert result["looks_like_id"] is True


def test_null_pct():
    df = pd.DataFrame({"a": [1, None, 3, None]})
    result = profile_columns(df)["a"]
    assert result["null_pct"] == 50.0
