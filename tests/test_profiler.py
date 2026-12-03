import numpy as np
import pandas as pd
import pytest

from src.profiler import profile_dataset


def test_dataset_overview():
    df = pd.DataFrame(
        {
            "age": [22, 25, 30, 100, None],
            "salary": [25000, 30000, 40000, 90000, 35000],
            "city": ["Chennai", "Delhi", "Chennai", "Mumbai", "Delhi"],
        }
    )
    result = profile_dataset(df)
    overview = result["dataset_overview"]
    assert overview["rows"] == 5
    assert overview["columns"] == 3
    assert overview["missing_cells"] == 1
    assert overview["duplicate_rows"] == 0


def test_missing_values():
    df = pd.DataFrame({"score": [10, 20, None, 40]})
    result = profile_dataset(df)
    assert result["column_profiles"]["score"]["missing_values"] == 1
    assert result["column_profiles"]["score"]["missing_percentage"] == 25.0


def test_iqr_outlier_detection():
    df = pd.DataFrame({"value": [10, 11, 12, 13, 100]})
    result = profile_dataset(df)
    assert result["column_profiles"]["value"]["iqr_outliers"] == 1


def test_duplicate_detection():
    df = pd.DataFrame({"name": ["A", "B", "A"]})
    result = profile_dataset(df)
    assert result["dataset_overview"]["duplicate_rows"] == 1


def test_empty_dataset():
    with pytest.raises(ValueError, match="empty"):
        profile_dataset(pd.DataFrame())


def test_all_missing_numeric_column():
    result = profile_dataset(pd.DataFrame({"value": [np.nan, np.nan]}))
    profile = result["column_profiles"]["value"]
    assert profile["mean"] is None
    assert profile["iqr_outliers"] == 0
    assert profile["zscore_outliers"] == 0


def test_constant_numeric_column():
    result = profile_dataset(pd.DataFrame({"value": [5, 5, 5, 5]}))
    profile = result["column_profiles"]["value"]
    assert profile["mean"] == 5.0
    assert profile["zscore_outliers"] == 0


def test_dataset_without_columns_is_rejected():
    df = pd.DataFrame(index=[0, 1, 2])
    with pytest.raises(ValueError, match="no columns"):
        profile_dataset(df)


def test_quality_score_uses_missing_and_duplicate_ratios():
    df = pd.DataFrame({"value": [1, 1, None, 3]})
    result = profile_dataset(df)
    assert result["dataset_overview"]["quality_score"] == 56.25
