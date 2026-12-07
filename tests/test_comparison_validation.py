"""Tests for strict forecasting model comparison validation."""

import numpy as np
import pandas as pd
import pytest 

from ts_forecasting_lab.comparison.validation import (
    validate_comparison_inputs,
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

# Create a reusable test dataset

def make_comparison_forecasts() -> pd.DataFrame:
    """Create two comparable forecasting model runs."""

    records = []

    for model_id, run_id, predictions in [
        ("seasonal_naive", "run_01", [9.0, 9.0, 9.0]),
        ("mean", "run_02", [4.5, 4.5, 4.5]),
    ]:

        for horizon, (actual, prediction) in enumerate(
            zip([10.0, 11.0, 12.0], predictions),
            start=1,
        ):

            records.append(
                {
                    "run_id": run_id,
                    "model_id": model_id,
                    "series_id": "series_01",
                    "fold_id": 1,
                    "forecast_origin": pd.Timestamp(
                        "2026-01-10"
                    ),
                    "target_timestamp": (
                        pd.Timestamp("2026-01-10")
                        + pd.Timedelta(days=horizon)
                    ),
                    "horizon": horizon,
                    "y_true": actual,
                    "y_pred": prediction,
                    "fit_status": "success",
                    "predict_status": "success",
                }
            )

    return pd.DataFrame(records)

# Test: Accept valid comparison inputs

def test_valid_comparison_inputs():

    forecasts = make_comparison_forecasts()

    result = validate_comparison_inputs(forecasts)

    assert result is None 

# Reject incorrect input types
# This single parametrized function generates five independent tests.
@pytest.mark.parametrize(
    "invalid_input",
    [None, [], {}, "forecasts", 123],
)
def test_rejects_invalid_input_type(invalid_input):

    with pytest.raises(
        TypeError,
        match="pandas DataFrame",
    ): 
        validate_comparison_inputs(invalid_input)


# Test to reject empty forecasts
def test_reject_empty_forecasts():

    forecasts = make_comparison_forecasts()

    forecasts = forecasts.iloc[0:0]

    with pytest.raises(
        ValueError,
        match="empty forecasts",
    ):
        validate_comparison_inputs(forecasts)


# Reject missing required columns

@pytest.mark.parametrize(
    "column",
    [
        "run_id",
        "model_id",
        "series_id",
        "fold_id",
        "forecast_origin",
        "target_timestamp",
        "horizon",
        "y_true",
        "y_pred",
        "fit_status",
        "predict_status", 
    ],
)
def test_rejects_missing_required_column(column):

    forecasts = make_comparison_forecasts()

    forecasts = forecasts.drop(columns=[column])

    with pytest.raises(
        ValueError,
        match="Missing required columns",
    ):
        validate_comparison_inputs(forecasts)


# Reject a single model comparison
def test_rejects_single_model():

    forecasts = make_comparison_forecasts()

    forecasts = forecasts.loc[
        forecasts["model_id"] == "mean"
    ].copy()

    with pytest.raises(
        ValueError,
        match="at least two distinct models",
    ):
        validate_comparison_inputs(forecasts)



# Reject missing model identifiers
def test_rejects_missing_model_id():

    forecasts = make_comparison_forecasts()

    forecasts.loc[0, "model_id"] = None

    with pytest.raises(
        ValueError, 
        match="Missing values in model_id",
    ):
        validate_comparison_inputs(forecasts)


# Individual model run validation 

# Test multiple runs of the same model
def test_reject_multiple_runs_per_model():

    forecasts = make_comparison_forecasts()

    forecasts.loc[0, "run_id"] = "run_03"

    with pytest.raises(
        ValueError,
        match="Multiple values found in run_id",
    ):
        validate_comparison_inputs(forecasts)

# Test Duplicate Forecast Observations

def test_rejects_duplicate_forecast_records():

    forecasts = make_comparison_forecasts()

    forecasts = pd.concat(
        [forecasts, forecasts.iloc[[0]]],
        ignore_index=True
    )

    with pytest.raises(
        ValueError,
        match="Duplicate forecast records",
    ): 
        validate_comparison_inputs(forecasts)


# Test unsuccessful fit and prediction statuses

@pytest.mark.parametrize(
    "column",
    ["fit_status", "predict_status"],
)
@pytest.mark.parametrize(
    "status",
    ["failed", "pending", "", None],
)
def test_rejects_unsuccessful_status(column, status):

    forecasts = make_comparison_forecasts()

    forecasts.loc[0, column] = status 

    with pytest.raises(
        ValueError,
        match=f"unsuccessful {column}",
    ):
        validate_comparison_inputs(forecasts)


# Test nonnumeric actuals and predictions

@pytest.mark.parametrize(
    "column",
    ["y_true", "y_pred"],
)
def test_rejects_non_numeric_values(column):

    forecasts = make_comparison_forecasts()

    forecasts[column] = forecasts[column].astype(
        object
    )

    forecasts.loc[0, column] = "invalid"

    with pytest.raises(
        ValueError,
        match="must be real numeric values", 
    ): 
        validate_comparison_inputs(forecasts)

# 5. Test Boolean Values

@pytest.mark.parametrize(
    "column",
    ["y_true", "y_pred"]
)
def test_rejects_boolean_values(column):

    forecasts = make_comparison_forecasts()

    forecasts[column] = True

    with pytest.raises(
        ValueError,
        match="must be real numeric values",
    ):
        validate_comparison_inputs(forecasts)


# test complex numbers

@pytest.mark.parametrize(
    "column",
    ["y_true","y_pred"],
)
def test_rejects_complex_values(column):

    forecasts = make_comparison_forecasts()

    forecasts[column] = forecasts[column].astype(
        complex
    )

    with pytest.raises(
        ValueError,
        match="must be real numeric values", 
    ):
        validate_comparison_inputs(forecasts)

# Test missing actual and predictions
@pytest.mark.parametrize(
    "column",
    ["y_true", "y_pred"],
)
def test_rejects_missing_numeric_values(column):

    forecasts = make_comparison_forecasts()

    forecasts.loc[0, column] = np.nan

    with pytest.raises(
        ValueError,
        match=f"missing values in {column}",
    ):
        validate_comparison_inputs(forecasts)


# test infinite values

@pytest.mark.parametrize(
    "column",
    ["y_true", "y_pred"]
)
@pytest.mark.parametrize(
    "value",
    [np.inf, -np.inf]
)
def test_rejects_infinite_values(column, value):

    forecasts = make_comparison_forecasts()

    forecasts.loc[0, column] = value

    with pytest.raises(
        ValueError,
        match="must contain finite values"
    ):
        validate_comparison_inputs(forecasts)



# Reject missing forecast observations

def test_rejects_missing_forecast_observations():

    forecasts = make_comparison_forecasts()

    forecasts = forecasts.drop(index=5)

    with pytest.raises(
        ValueError,
        match="Missing observations: 1", 
    ):
        validate_comparison_inputs(forecasts)



# Reject extra forecast observations

def test_rejects_extra_forecast_observations():

    forecasts = make_comparison_forecasts()

    extra = forecasts.iloc[[5]].copy()

    extra["horizon"] = 4

    extra["target_timestamp"] = pd.Timestamp(
        "2026-01-14"
    )

    forecasts = pd.concat(
        [forecasts, extra],
        ignore_index=True
    )

    with pytest.raises(
        ValueError,
        match="Extra observations: 1"
    ):
        validate_comparison_inputs(forecasts)


# Reject mismatched observation keys

@pytest.mark.parametrize(
    "column, value",
    [
        ("series_id", "series_02"),
        ("fold_id", 2),
        (
            "forecast_origin",
            pd.Timestamp("2026-01-09"),
        ),
        (
            "target_timestamp",
            pd.Timestamp("2026-01-15"),
        ),
        ("horizon", 4),
    ],
)
def test_rejects_mismatched_observation_keys(
    column,
    value, 
):
    forecasts = make_comparison_forecasts()

    forecasts.loc[5, column] = value

    with pytest.raises(
        ValueError,
        match="different forecast observations",
    ):
        validate_comparison_inputs(forecasts)


# reject inconsistent ground-truth values

def test_rejects_inconsistent_actual_values():

    forecasts = make_comparison_forecasts()

    forecasts.loc[5, "y_true"] = 99.0

    with pytest.raises(
        ValueError,
        match="inconsistent actual values",
    ):
        validate_comparison_inputs(forecasts)


# Accept different predictions

def test_accepts_different_predictions():

    forecasts = make_comparison_forecasts()

    forecasts.loc[
        forecasts["model_id"] == "mean",
        "y_pred",
    ] = -100.0

    assert validate_comparison_inputs(
        forecasts
    ) is None 


# Accept different row ordering 

def test_accepts_different_row_order():

    forecasts = make_comparison_forecasts()

    shuffled = forecasts.sample(
        frac=1,
        random_state=42,
    ).reset_index(drop=True)

    assert validate_comparison_inputs(
        shuffled
    ) is None


# Accept three or more models:

def test_accepts_multiple_models():

    forecasts = make_comparison_forecasts()

    third_model = forecasts.loc[
        forecasts["model_id"] == "mean"
    ].copy()

    third_model["model_id"] = "third_model"
    third_model["run_id"] = "run_03"
    third_model["y_pred"] = 8.0

    combined= pd.concat(
        [forecasts, third_model],
        ignore_index=True,
    )

    assert combined["model_id"].nunique() == 3

    assert validate_comparison_inputs(
        combined
    ) is None


# Reject an invalid third model

def test_rejects_inconsistent_third_model():

    forecasts = make_comparison_forecasts()

    third_model = forecasts.loc[
        forecasts["model_id"] == "mean"
    ].copy()

    third_model["run_id"] = "run_03"
    third_model["model_id"] = "third_model"

    third_model["y_true"] = 99.0

    combined = pd.concat(
        [forecasts, third_model],
        ignore_index=True,
    )

    with pytest.raises(
        ValueError,
        match="inconsistent actual values",
    ):
        validate_comparison_inputs(combined)


def test_comparison_does_not_mutate_input():

    forecasts = make_comparison_forecasts()
    before = forecasts.copy(deep=True)
    validate_comparison_inputs(forecasts)

    pd.testing.assert_frame_equal(
        forecasts,
        before,
    )



def test_accepts_actual_backtesting_outputs():

    data = pd.DataFrame({
        "date": pd.date_range(
            "2026-01-01",
            periods=20,
            freq="D",
        ),
        "sales": list(range(20)),
    })

    dataset = ForecastDataset(
        data=data,
        timestamp_col="date",
        target_col="Sales",
        frequency="D",
    )

    config = BacktestConfig(
        strategy="expanding",
        initial_train_size=10,
        horizon=3,
        step=3,
        gap=0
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

    assert len(combined) == 18

    assert combined["model_id"].nunique() == 2

    assert validate_comparison_inputs(
        combined
    ) is None

