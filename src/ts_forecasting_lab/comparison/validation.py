import numpy as np
import pandas as pd

from ts_forecasting_lab.evaluation.validation import (
    validate_forecast_structure,
)

MATCHING_COLUMNS = [
    "series_id",
    "fold_id",
    "forecast_origin",
    "target_timestamp",
    "horizon",
]

REQUIRED_COLUMNS = [
    "run_id",
    "model_id",
    *MATCHING_COLUMNS,
    "y_true",
    "y_pred",
    "fit_status",
    "predict_status",
]

def validate_comparison_inputs(
        forecasts: pd.DataFrame,
) -> None:
    """Validate forecast records for strict model comparison."""

    if not isinstance(forecasts, pd.DataFrame):
        raise TypeError(
            "Forecasts must be pandas DataFrame."
        )

    if forecasts.empty:
        raise ValueError(
            "Cannot compare empty forecasts."
        )

    missing = set(REQUIRED_COLUMNS) - set(forecasts.columns)

    if missing:
        raise ValueError(
            f"Missing required columns: {sorted(missing)}"
        )

    if forecasts["model_id"].isna().any():
        raise ValueError(
            "Missing values in model_id."
        )

    if forecasts["model_id"].nunique() < 2:
        raise ValueError(
            "Comparison requires at least two distinct models."
        )