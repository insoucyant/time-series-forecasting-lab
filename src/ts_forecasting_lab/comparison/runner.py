"""Orchestrate comparison across forecasting models."""

from dataclasses import dataclass

import pandas as pd

from ts_forecasting_lab.comparison.alignment import (
    align_forecasts,
)

from ts_forecasting_lab.evaluation.runner import (
    evaluate_forecasts,
)

RANKING_METRICS = (
    "mae",
    "mse",
    "rmse",
)