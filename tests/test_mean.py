"""Unit tests for the MeanForecaster class."""

import pandas as pd
import numpy as np
import pytest 
import joblib 

from ts_forecasting_lab.models.base import (
    BaseForecaster,
    ForecastResult,
)

from ts_forecasting_lab.models.statistical.mean import (
    MeanForecaster,
)

@pytest.fixture
def sample_data():
    """Return a simple training dataset for testing."""
    return pd.DataFrame({
        "y": list(range(10))
    })

def test_mean_calculation(sample_data):
    """Test that the mean is calculated correctly."""
    model = MeanForecaster()
    model.fit(sample_data)

    assert model.mean_ == pytest.approx(4.5), "Mean calculation is incorrect."


def test_forecast_values(sample_data):
    """Test that the forecast values are correct."""

    model = MeanForecaster()
    model.fit(sample_data)
    result = model.predict(horizon=3)

    assert result.predictions["yhat"].tolist() == pytest.approx(
        [4.5, 4.5, 4.5]
    ), "Forecasted values are incorrect."

@pytest.mark.parametrize(
    "horizon",
    [1, 3, 10, 100],
)
def test_forecast_length(sample_data, horizon):
    """Test that the forecast length matches the specified horizon."""

    model = MeanForecaster()
    model.fit(sample_data)
    result = model.predict(horizon=horizon)

    assert len(result.predictions) == horizon, (
        f"Forecast length {len(result.predictions)} does not match horizon {horizon}."
    )
    assert result.horizon == horizon, (
        f"Result horizon {result.horizon} does not match specified horizon {horizon}."
    )

def test_forecast_steps(sample_data):
    """Test that the forecast steps are correct."""

    model = MeanForecaster()
    model.fit(sample_data)
    result = model.predict(horizon=5)

    assert result.predictions["step"].tolist() == [
        1, 2, 3, 4, 5
    ], "Forecast steps are incorrect."

@pytest.mark.parametrize(
    "values, expected_mean",
    [
        ([5, 5, 5, 5], 5.0),
        ([-10, -20, -30], -20.0),
        ([0, 0, 0], 0.0),
        ([6], 6.0),
        ([2.5, 3.5, 4.5], 3.5),
    ],
)
def test_mean_for_different_series(values, expected_mean):
    """Test that the mean is calculated correctly for different series."""

    data = pd.DataFrame({"y": values})
    model = MeanForecaster()
    model.fit(data)
    result = model.predict(horizon=3)

    assert model.mean_ == pytest.approx(expected_mean), (
        f"Mean calculation is incorrect for values {values}."
        f"Expected {expected_mean}, got {model.mean_}."
    )

    assert model.mean_ == pytest.approx(expected_mean), (
        f"Mean calculation is incorrect for values {values}."
        f"Expected {expected_mean}, got {model.mean_}."
    )

    assert result.predictions["yhat"].tolist() == pytest.approx(
        [expected_mean] * 3
    ), (
        f"Forecasted values are incorrect for values {values}."
        f"Expected {[expected_mean] * 3}, got {result.predictions['yhat'].tolist()}."
    )


# Input Validation Tests

def test_missing_target_column():
    """Test that an error is raised if the 'y' column is missing."""
    
    data = pd.DataFrame({"sales": [1, 2, 3]})
    model = MeanForecaster()

    with pytest.raises(ValueError, match="y"):
        model.fit(data)

def test_empty_training_data():
    """Test that an error is raised if the training data is empty."""

    data = pd.DataFrame({"y": []})
    model = MeanForecaster()

    with pytest.raises(ValueError, match="empty"):
        model.fit(data)

def test_non_numeric_training_data():
    """Test that an error is raised if the training data is non-numeric."""

    data = pd.DataFrame({"y": ["a", "b", "c"]})
    model = MeanForecaster()

    with pytest.raises(ValueError, match="numeric"):
        model.fit(data)

@pytest.mark.parametrize(
    "invalid_value", 
    [np.nan, np.inf, -np.inf], 
)
def test_non_finite_training_data(invalid_value):
    """Test that an error is raised if the training data contains non-finite values."""

    data = pd.DataFrame({"y": [1, 2, invalid_value]})
    model = MeanForecaster()

    with pytest.raises(ValueError, match="finite"):
        model.fit(data)


@pytest.mark.parametrize(
    "horizon",
    [0, -1, -10],
)
def test_invalid_forecast_horizon(sample_data, horizon):
    """Test that an error is raised if the forecast horizon is invalid."""

    model = MeanForecaster()
    model.fit(sample_data)

    with pytest.raises(ValueError, match="horizon"):
        model.predict(horizon=horizon)


# Model Lifecycle Tests
#**********************

def test_initial_model_state():
    """Test that the model is not fitted upon initialization."""

    model = MeanForecaster()

    assert not model.is_fitted, "Model should not be fitted upon initialization."
    assert model.mean_ is None, "Mean should be None upon initialization."

def test_model_state_after_fit(sample_data):
    """Test that the model state is updated correctly after fitting."""

    model = MeanForecaster()
    model.fit(sample_data)

    assert model.is_fitted is True, "Model should be fitted after calling fit()."
    assert model.mean_ == pytest.approx(4.5), "Mean should be calculated correctly after fitting."

def test_fit_returns_self(sample_data):
    """Test that the fit method returns the model instance itself."""

    model = MeanForecaster()

    fitted_model = model.fit(sample_data)

    assert fitted_model is model, "fit() should return the model instance itself."

def test_refitting_updates_mean():
    """Test that refitting the model updates the mean correctly."""

    model = MeanForecaster()

    first_data = pd.DataFrame({"y": [1, 2, 3]})
    second_data = pd.DataFrame({"y": [10, 20, 30]})

    model.fit(first_data)

    assert model.mean_ == pytest.approx(2.0), "Mean should be 2.0 after first fit."

    model.fit(second_data)

    assert model.mean_ == pytest.approx(20.0), "Mean should be updated to 20.0 after refitting."

    result = model.predict(horizon=3)

    assert result.predictions["yhat"].tolist() == pytest.approx(
        [20.0, 20.0, 20.0]
    ), "Forecasted values should reflect the updated mean after refitting."



def test_fit_does_not_modify_input(sample_data):
    """Test that the fit method does not modify the input data."""

    original_data = sample_data.copy()

    model = MeanForecaster()
    model.fit(sample_data)

    pd.testing.assert_frame_equal(
        sample_data,
        original_data,
        check_dtype=True,
        check_index_type=True,
        check_column_type=True,
        check_frame_type=True,
        obj="Input data should not be modified by fit() method."
    )


def test_predict_before_fit():
    model = MeanForecaster()

    with pytest.raises(RuntimeError, match="fitted"):
        model.predict(horizon=3)


# Model interface tests.
#*********************************************************

def test_model_inherits_base_forecaster():
    """Test that MeanForecaster inherits from BaseForecaster."""

    model = MeanForecaster()

    assert isinstance(model, BaseForecaster), (
        "MeanForecaster should inherit from BaseForecaster."
    )

def test_forecast_result_type(sample_data):
    """Test that the predict method returns a ForecastResult instance."""

    model = MeanForecaster()
    model.fit(sample_data)
    result = model.predict(horizon=3)

    assert isinstance(result, ForecastResult), (
        "predict() should return an instance of ForecastResult."
    )

def test_forecast_metadata(sample_data):
    """Test that the forecast metadata contains the correct model name and the correct training mean."""

    model = MeanForecaster()
    model.fit(sample_data)
    result = model.predict(horizon=3)


    assert result.model_name == "mean", (
        "Forecast metadata should contain the correct model name."
    )
    
    assert model.mean_ == pytest.approx(4.5), (
        "Forecast metadata should contain the correct training mean."
    )


def test_model_information():
    """Test that get_model_info() returns the correct model information."""

    model = MeanForecaster()
    info = model.get_model_info()

    assert info["model_name"] == "baseline", (
        "get_model_info() should return the correct model name."
    )

    assert info["supports_exogenous_variables"] is False, (
        "get_model_info() should indicate that the model does not support exogenous variables."
    )

    assert info["supports_probabilistic_forecast"] is False, (
        "get_model_info() should indicate that the model does not support probabilistic forecasts."
    )


# Model persistence tests.
#*********************************************************

def test_model_save(sample_data, tmp_path):
    """Test that the model can be saved to disk."""

    model = MeanForecaster()
    model.fit(sample_data)

    model_path = tmp_path / "mean_model.joblib"

    model.save(model_path)

    assert model_path.is_file(), "Model file should exist after saving."

def test_model_load(sample_data, tmp_path):
    """Test that a saved model can be loaded from disk."""

    model = MeanForecaster()
    model.fit(sample_data)

    model_path = tmp_path / "mean_model.joblib"

    model.save(model_path)

    loaded_model = MeanForecaster.load(model_path)

    assert isinstance(loaded_model, MeanForecaster), (
        "Loaded model should be an instance of MeanForecaster."
    )

    assert loaded_model.is_fitted is True, (
        "Loaded model should be marked as fitted."
    )

    assert loaded_model.mean_ == pytest.approx(4.5), (
        "Loaded model should retain the correct mean value."
    )


def test_forecast_after_loading(sample_data, tmp_path):
    """Test that the loaded model can still make forecasts."""

    model = MeanForecaster()
    model.fit(sample_data)

    original_result = model.predict(horizon=5)

    model_path = tmp_path / "mean_model.joblib"

    model.save(model_path)

    loaded_model = MeanForecaster.load(model_path)

    loaded_result = loaded_model.predict(horizon=5)

    pd.testing.assert_frame_equal(
        original_result.predictions,
        loaded_result.predictions,
        check_dtype=True,
        check_index_type=True,
        check_column_type=True,
        check_frame_type=True,
        obj="Loaded model's predictions should match the original model's predictions."
    )

    assert original_result.metadata == loaded_result.metadata, (
        "Loaded model's metadata should match the original model's metadata."
    )

    assert original_result.horizon == loaded_result.horizon, (
        "Loaded model's horizon should match the original model's horizon."
    )

    assert original_result.model_name == loaded_result.model_name, (
        "Loaded model's name should match the original model's name."
    )

    assert original_result.model_name == loaded_result.model_name, (
        "Loaded model's name should match the original model's name."
    )


def test_load_incompatible_object(tmp_path):
    """Test that loading an incompatible object raises a TypeError."""

    model_path = tmp_path / "incompatible_model.joblib"

    joblib.dump({"value": 4.5}, model_path)

    with pytest.raises(TypeError):
        MeanForecaster.load(model_path)



