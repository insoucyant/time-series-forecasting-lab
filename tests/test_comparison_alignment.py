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

from ts_forecasting_lab.data.dataset import (
    ForecastDataset,
)

from ts_forecasting_lab.backtesting.splitter import (
    BacktestConfig,
)

from ts_forecasting_lab.backtesting.runner import (
    run_backtest,
)

from ts_forecasting_lab.models.statistical.naive import (
    SeasonalNaiveForecaster,
)

from ts_forecasting_lab.models.statistical.mean import (
    MeanForecaster,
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


# Test the exact output columns. We are testing both column names and column ordering. This is important because downstream components depend on a predictable output schema.

def test_alignment_output_columns():

    forecasts = make_alignment_forecasts()
    aligned = align_forecasts(forecasts)

    expected_column = [
    *MATCHING_COLUMNS,
    "y_true",
    "y_pred__mean",
    "y_pred__seasonal_naive",
]

    assert aligned.columns.tolist() == expected_column

# Test Prediction Preservations

@pytest.mark.parametrize(
    "model_id, expected",
    [
        ("seasonal_naive", [9.0, 9.0, 9.0]),
        ("mean", [4.5, 4.5, 4.5]),
    ],
)
def test_alignment_preserves_predictions(
    model_id,
    expected,
):

    forecasts = make_alignment_forecasts()

    aligned = align_forecasts(forecasts)

    np.testing.assert_array_equal(
        aligned[f"y_pred__{model_id}"].to_numpy(),
        np.array(expected),
    )



# Test Observation key preservation

def test_alignment_preserves_observation_keys():

    forecasts = make_alignment_forecasts()
    aligned = align_forecasts(forecasts)

    expected = (
        forecasts[MATCHING_COLUMNS]
        .drop_duplicates()
        .sort_values(MATCHING_COLUMNS)
        .reset_index(drop=True)
    )

    pd.testing.assert_frame_equal(
        aligned[MATCHING_COLUMNS],
        expected
    )


# Test observation uniqueness
def test_alignment_has_unique_observations():

    forecasts = make_alignment_forecasts()
    aligned = align_forecasts(forecasts)

    assert not aligned.duplicated(
        subset=MATCHING_COLUMNS
    ).any()


# Test the complete expected DataFrame
# Most comprehensive test in the current category

def test_alignment_exact_expected_output():

    forecasts = make_alignment_forecasts()
    aligned = align_forecasts(forecasts)

    expected = pd.DataFrame(
        {
            "series_id": ["series_01"] * 3,
            "fold_id": [1, 1, 1],
            "forecast_origin":  [
                pd.Timestamp("2026-01-10")
            ] * 3,
            "target_timestamp": pd.date_range(
                "2026-01-11",
                periods=3,
                freq="D"
            ),
            "horizon": [1, 2, 3],
            "y_true": [10.0, 11.0, 12.0],
            "y_pred__mean": [4.5, 4.5, 4.5],
            "y_pred__seasonal_naive": [9.0, 9.0, 9.0],
        }
    )

    pd.testing.assert_frame_equal(
        aligned,
        expected,
    )





def test_alignment_preserves_actual_values():
    forecasts = make_alignment_forecasts()
    aligned = align_forecasts(forecasts)

    np.testing.assert_array_equal(
        aligned["y_true"].to_numpy(),
        np.array([10.0, 11.0, 12.0]),
    )


# Category: Rejection of Invalid Inputs


# Reject Empty forecasts
def test_alignment_rejects_empty_forecasts():

    forecasts = make_alignment_forecasts()

    forecasts = forecasts.iloc[0:0]

    with pytest.raises(
        ValueError,
        match="Cannot compare empty forecasts",
    ):
        align_forecasts(forecasts)

# Reject single model inputs

def test_alignment_rejects_single_model():

    forecasts = make_alignment_forecasts()

    filt = forecasts["model_id"] == "mean"
    forecasts = forecasts.loc[filt].copy()

    with pytest.raises(
        ValueError,
        match="at least two distinct model",
    ):
        align_forecasts(forecasts)


# Reject mismatched observations

def test_alignment_rejects_missing_observations():

    forecasts = make_alignment_forecasts()
    forecasts = forecasts.drop(index=5)

    with pytest.raises(
        ValueError,
        match="different forecast observations",
    ):
        align_forecasts(forecasts)


# Reject incosistent ground truth

def test_alignment_rejects_inconsistent_actuals():

    forecasts = make_alignment_forecasts()
    forecasts.loc[5, "y_true"] = 99.0

    with pytest.raises(
        ValueError,
        match="inconsistent actual values",
    ):
        align_forecasts(forecasts)


# Reject duplicate forecast records

def test_alignment_rejects_duplicate_forecasts():

    forecasts = make_alignment_forecasts()

    forecasts = pd.concat(
        [forecasts, forecasts.iloc[[0]]],
        ignore_index=True,
    )

    with pytest.raises(
        ValueError,
        match="Duplicate forecast records",
    ):
        align_forecasts(forecasts)




# Category — Determinism, immutability and alignment across multiple models, folds and time series.

# Test input immutability
def test_alignment_does_not_mutate_input():

    forecasts = make_alignment_forecasts()
    before = forecasts.copy(deep=True)
    align_forecasts(forecasts)

    pd.testing.assert_frame_equal(
        forecasts,
        before,
    )


# Test row order invariance
def test_alignment_is_row_order_invariant():

    forecasts = make_alignment_forecasts()

    shuffled = forecasts.sample(
        frac=1,
        random_state=42,
    ).reset_index(drop=True)

    original_aligned = align_forecasts(
        forecasts
    )

    shuffled_aligned = align_forecasts(
        shuffled
    )

    pd.testing.assert_frame_equal(
        original_aligned,
        shuffled_aligned
    )

# Test alignment across three models

def test_alignment_supports_multipe_models():

    forecasts = make_alignment_forecasts()

    filt = forecasts["model_id"] == "mean"
    third_model = forecasts.loc[filt].copy()

    third_model["model_id"] = "third_model"
    third_model["run_id"] = "run_03"
    third_model["y_pred"] = [8.0, 9.0, 10.0]

    combined = pd.concat(
        [forecasts, third_model],
        ignore_index=True,
    )

    aligned = align_forecasts(combined)

    assert aligned.shape == (3, 9)

    np.testing.assert_array_equal(
        aligned["y_pred__third_model"].to_numpy(),
        np.array([8.0, 9.0, 10.0]),
    )


# Test Alignment across many folds
def test_alignment_supports_multiple_folds():

    forecasts = make_alignment_forecasts()

    second_fold = forecasts.copy()
    second_fold["fold_id"] = 2
    second_fold["forecast_origin"] += pd.Timedelta(
        days=3
    )
    second_fold["target_timestamp"] += pd.Timedelta(
        days=3
    )
    second_fold["y_pred"] += 3.0
    second_fold["y_true"] += 3.0

    combined = pd.concat(
        [forecasts, second_fold],
        ignore_index=True,
    )

    aligned = align_forecasts(combined)

    assert aligned.shape == (6, 8)

    assert aligned["fold_id"].to_list() == [
        1, 1, 1, 2, 2, 2
    ]

    np.testing.assert_array_equal(
        aligned["y_true"].to_numpy(),
        np.array([
            10.0, 11.0, 12.0,
            13.0, 14.0, 15.0,
        ]),
    )


# Test alignmnet across multiple time series
def test_alignment_supports_multiple_series():

    forecasts = make_alignment_forecasts()

    second_series = forecasts.copy()
    second_series["series_id"] = "series_02"
    second_series["y_true"] += 100.0
    second_series["y_pred"] += 100.0

    combined = pd.concat(
        [forecasts, second_series],
        ignore_index= True,
    )

    aligned = align_forecasts(combined)

    assert aligned["series_id"].tolist() == (
        ["series_01"] * 3
        + ["series_02"] * 3   
    )

    np.testing.assert_array_equal(
        aligned["y_true"].to_numpy(),
        np.array([
            10.0, 11.0, 12.0,
            110.0, 111.0, 112.0,
        ]),
    )


# test overlapping forecast windows
def test_alignment_preserves_overlapping_windows():

    forecasts = make_alignment_forecasts()
    second_fold = forecasts.copy()
    second_fold["fold_id"] = 2
    second_fold["forecast_origin"] += pd.Timedelta(
        days=1
    )
    second_fold["target_timestamp"] += pd.Timedelta(
        days=1
    )
    second_fold["y_true"] += 1.0
    second_fold["y_pred"] += 1.0

    combined = pd.concat(
        [forecasts, second_fold],
        ignore_index=True,
    )
    aligned = align_forecasts(combined)

    assert len(aligned) == 6

    assert aligned["target_timestamp"].nunique() == 4

    assert not aligned.duplicated(
        subset=MATCHING_COLUMNS
    ).any()



# Category - Backtesting Integration

def test_alignment_with_actual_backtesting_outputs():

    data = pd.DataFrame(
        {
            "date": pd.date_range(
                "2026-01-01",
                periods=20,
                freq="D",
            ),
            "sales": list(range(20))
        }
    )

    dataset = ForecastDataset(
        data=data,
        timestamp_col="date",
        target_col="sales",
        frequency="D",
    )

    config = BacktestConfig(
        strategy="expanding",
        initial_train_size=10,
        horizon=3,
        step=3,
        gap=0,
    )

    naive_forecasts = run_backtest(
        dataset=dataset,
        config=config, 
        model_factory=lambda: SeasonalNaiveForecaster(
            season_length=1
        ),
        run_id="naive_run",
    )

    mean_forecasts = run_backtest(
        dataset=dataset,
        config=config,
        model_factory=MeanForecaster,
        run_id="mean_run",
    )

    combined = pd.concat(
        [naive_forecasts, mean_forecasts],
        ignore_index=True,
    )

    aligned = align_forecasts(combined)

    assert combined.shape == (18, 11)

    assert aligned.shape == (9, 8)

    assert not aligned.isna().any().any()

    np.testing.assert_array_equal(
        aligned["y_true"].to_numpy(),
        np.array([
            10, 11, 12,
            13, 14, 15,
            16, 17, 18,
        ]),
    )

    np.testing.assert_array_equal(
        aligned["y_pred__seasonal_naive"].to_numpy(),
        np.array([
            9.0, 9.0, 9.0,
            12.0, 12.0, 12.0,
            15.0, 15.0, 15.0,
        ]),
    )

    np.testing.assert_array_equal(
        aligned["y_pred__mean"].to_numpy(),
        np.array([
            4.5, 4.5, 4.5,
            6.0, 6.0, 6.0,
            7.5, 7.5, 7.5,
        ]),
    )

