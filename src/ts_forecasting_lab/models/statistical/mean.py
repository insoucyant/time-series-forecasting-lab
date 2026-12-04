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

    def fit(
            self, 
            data: pd.DataFrame,
            **kwargs: Any,
    ) -> BaseForecaster:
        """Calculate the mean of the training data."""

        if "y" not in data.columns:
            raise ValueError(
                "Input data must contain a 'y' column."
            )

        if data.empty:
            raise ValueError(
                "Training data must not be empty."
            )

        if not pd.api.types.is_numeric_dtype(data["y"]):
            raise ValueError(
                "Target value must be numeric."
            ) 

        values = data["y"].to_numpy(dtype=np.float64)

        if not np.isfinite(values).all():
            raise ValueError(
                "Target values must be finite."
            )

        self.mean_ = float(np.mean(values))
        self.is_fitted = True

        return self 


    def predict(
            self,
            horizon: int, 
            **kwargs: Any,
    ) -> ForecastResults:
        """Return the mean of the training data as the forecast for the specified horizon."""

        self._check_is_fitted()

        if horizon <= 0:
            raise ValueError(
                "horizon must be greater than zero."
            )

        assert self.mean_ is not None

        predictions = pd.DataFrame(
            {
                "step": range(1, horizon + 1),
                "yhat": [self.mean_] * horizon,
            }
        )

        return ForecastResults(
            predictions=predictions,
            horizon=horizon,
            model_name=self.model_name,
            metadata={"training_mean": self.mean_},
        )

    def save(self, path: Path) -> None:
        """Save the model to disk."""

        joblib.dump(self, Path)


    @classmethod
    def load(cls, path: Path) -> BaseForecaster:
        """Load a previously saved model."""

        model = joblib.load(path)

        if not isinstance(model, cls):
            raise TypeError(
                f"Loaded object is not a {cls.__name__}"
            )

        return model 

    def get_model_info(self) -> dict[str, Any]:
        """Return model metadata."""

        info = super().get_model_info()

        info.update(
            {
                "model_type": "baseline",
                "supports_exogenous_variables": False,
                "support_probabilistic_forecast": False,
            }
           
        )

        return info 
        

