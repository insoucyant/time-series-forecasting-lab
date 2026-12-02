"""Mean Forecasting Baseline."""

from pathlib import Path
from typing import Any

import joblib
import pandas as pd
import numpy as np

from ts_forecasting_lab.models.base import (
    BaseForecaster,
    ForecastResults,
)

class MeanForecaster(BaseForecaster):
    """
    Forecast future values using the mean of the training data.
    """

    def __init__(self) -> None:
        super().__init__(model_name="mean")

        self.mean_: float | None = None 

