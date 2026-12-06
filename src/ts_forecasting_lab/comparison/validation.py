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