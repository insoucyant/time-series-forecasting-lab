"""Unit tests for the MeanForecaster class."""

import pandas as pd
import numpy as np
import pytest 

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

    assert result.predictions == pytest.approx(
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


