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

    
    