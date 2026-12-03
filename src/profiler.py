
import pandas as pd
import numpy as np
from scipy import stats


def profile_dataset(df: pd.DataFrame) -> dict:
    """Generate a comprehensive statistical profile of a dataset."""

    if df.empty:
        raise ValueError("The uploaded dataset is empty.")

    total_rows, total_columns = df.shape

    # Missing values
    missing_counts = df.isnull().sum()
    missing_percentage = (missing_counts / total_rows * 100).round(2)

    # Duplicate records
    duplicate_count = int(df.duplicated().sum())

    # Column-level profiling
    column_profiles = {}

    for column in df.columns:
        series = df[column]
        non_null = series.dropna()

        profile = {
            "data_type": str(series.dtype),
            "missing_values": int(series.isnull().sum()),
            "missing_percentage": float(missing_percentage[column]),
            "unique_values": int(series.nunique()),
        }

        if pd.api.types.is_numeric_dtype(series):
            profile.update({
                "mean": float(non_null.mean()) if not non_null.empty else None,
                "median": float(non_null.median()) if not non_null.empty else None,
                "std": float(non_null.std()) if len(non_null) > 1 else None,
                "min": float(non_null.min()) if not non_null.empty else None,
                "max": float(non_null.max()) if not non_null.empty else None,
            })

            if not non_null.empty:
                q1 = non_null.quantile(0.25)
                q3 = non_null.quantile(0.75)
                iqr = q3 - q1
                lower_bound = q1 - 1.5 * iqr
                upper_bound = q3 + 1.5 * iqr

                profile["iqr_outliers"] = int(
                    ((non_null < lower_bound) | (non_null > upper_bound)).sum()
                )

                z_scores = np.abs(stats.zscore(non_null, nan_policy="omit"))
                profile["zscore_outliers"] = (
                    int((z_scores > 3).sum())
                    if np.isfinite(z_scores).all()
                    else 0
                )
            else:
                profile["iqr_outliers"] = 0
                profile["zscore_outliers"] = 0

        else:
            profile["top_values"] = (
                non_null.value_counts().head(5).to_dict()
            )

        column_profiles[str(column)] = profile

    # Correlation matrix for numeric columns
    numeric_df = df.select_dtypes(include=np.number)
    correlation_matrix = (
        numeric_df.corr().round(3).to_dict()
        if numeric_df.shape[1] >= 2
        else {}
    )

    # Explainable data quality score
    missing_ratio = float(df.isnull().sum().sum() / (total_rows * total_columns))
    duplicate_ratio = duplicate_count / total_rows

    quality_score = round(
        max(0, 100 * (1 - missing_ratio) * (1 - duplicate_ratio)),
        2
    )

    return {
        "dataset_overview": {
            "rows": total_rows,
            "columns": total_columns,
            "duplicate_rows": duplicate_count,
            "missing_cells": int(df.isnull().sum().sum()),
            "memory_usage_kb": round(
                df.memory_usage(deep=True).sum() / 1024, 2
            ),
            "quality_score": quality_score,
        },
        "column_profiles": column_profiles,
        "correlation_matrix": correlation_matrix,
    }
