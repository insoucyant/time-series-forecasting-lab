"""Tests for observation-level forecast alignment."""

import numpy as np
import pandas as pd
import pytest 

from ts_forecasting_lab.comparison.alignment import (
    align_forecasts,
)

from ts_forecasting_lab.comparison.validation import (
    MATCHING_COLUMNS,
)


# Create the test data.
# We are using a small dataset for which we know the exact expercted output.
# If several test modules require this same fixture, we can centralize it in conftest.py
def make_alignment_forecasts() -> pd.DataFrame:

    records = []

    for model_id, run_id, predictions in [
        ("seasonal_naive", "run_01", [9.0, 9.0, 9.0]),
        ("mean", "run_02", [4.5, 4.5, 4.5]),
    ]:
        for horizon, (actual, prediction) in enumerate(
            zip([10.0, 11.0, 12.0], predictions),
            start=1,
        ):

            records.append({
                "run_id": run_id,
                "model_id": model_id,
                "series_id": "series_01",
                "fold_id": 1,
                "forecast_origin": pd.Timestamp(
                    "2026-01-10"
                ),
                "target_timestamp": pd.Timestamp(
                    "2026-01-10"
                ) + pd.Timedelta(days=horizon),
                "horizon": horizon,
                "y_true": actual,
                "y_pred": prediction,
                "fit_status": "success",
                "predict_status": "success",
            })

    return pd.DataFrame(records)


# Test Category: Output structure and numerical correctness

# Test the return type

def test_alignment_returns_dataframe():

    forecasts = make_alignment_forecasts()
    aligned = align_forecasts(forecasts)
    assert isinstance(aligned, pd.DataFrame)


# Test the output Shape

def test_alignment_output_shape():
    forecasts = make_alignment_forecasts()
    aligned = align_forecasts(forecasts)
    assert forecasts.shape == (6, 11)
    assert aligned.shape == (3, 8)


# Test the exact output columns

def test_alignment_output_columns():

    forecasts = make_alignment_forecasts()
    aligned = align_forecasts(forecasts)

    expected_column = [
        *MATCHING_COLUMNS,
        "y_true",
        "y_pred_mean",
        "y_pred_seasonal_naive",
    ]

    assert aligned.columns.tolist() == expected_column
