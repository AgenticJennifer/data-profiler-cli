import pandas as pd
from profiler.quality import assess_quality


def test_placeholder_strings_detected():
    df = pd.DataFrame({"notes": ["fine", "n/a", "N/A", "tbd", "also fine"]})
    result = assess_quality(df)
    assert "notes" in result["columns_with_issues"]
    assert result["columns_with_issues"]["notes"]["placeholder_strings"]["found"] is True


def test_sentinel_values_detected():
    df = pd.DataFrame({"score": [85, 9999, 72, 9999, 91]})
    result = assess_quality(df)
    assert "score" in result["columns_with_issues"]
    assert 9999.0 in result["columns_with_issues"]["score"]["suspicious_numeric_sentinels"]["values"]


def test_clean_column_not_flagged():
    df = pd.DataFrame({"clean": [1, 2, 3, 4, 5]})
    result = assess_quality(df)
    assert "clean" not in result["columns_with_issues"]


def test_date_strings_not_flagged_as_numeric():
    """Dashes in dates (2024-01-15) must not get misread as numeric after
    stripping minus signs — this was a real bug caught while building this
    tool against the messy sample fixture."""
    df = pd.DataFrame({"signup_date": ["2024-01-15", "2024-02-20", "2024-03-11", "2024-04-30"]})
    result = assess_quality(df)
    assert "signup_date" not in result["columns_with_issues"]


def test_negative_numbers_stored_as_string_still_detected():
    df = pd.DataFrame({"value": ["-5", "-10", "12", "8", "-3"]})
    result = assess_quality(df)
    assert "value" in result["columns_with_issues"]
    assert result["columns_with_issues"]["value"]["numeric_stored_as_string"] is True


def test_duplicate_row_count():
    df = pd.DataFrame({"a": [1, 1, 2], "b": ["x", "x", "y"]})
    result = assess_quality(df)
    assert result["duplicate_row_count"] == 1
