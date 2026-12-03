
import pandas as pd
import pytest

from src.profiler import profile_dataset


def test_dataset_overview():
    df = pd.DataFrame({
        "age": [22, 25, 30, 100, None],
        "salary": [25000, 30000, 40000, 90000, 35000],
        "city": ["Chennai", "Delhi", "Chennai", "Mumbai", "Delhi"]
    })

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
    df = pd.DataFrame()

    with pytest.raises(ValueError):
        profile_dataset(df)
