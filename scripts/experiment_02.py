# Can we run multiple forecasting models under identical experimental conditions without modifying our backtesting and evaluation engines?

"""Compare forecasting baselines under a common backtesting protocol."""

from uuid import uuid4 
import pandas as pd

from ts_forecasting_lab.data.dataset import ForecastDataset
from ts_forecasting_lab.models.statistical.naive import (
    SeasonalNaiveForecaster,
)
from ts_forecasting_lab.models.statistical.mean import (
    MeanForecaster,
)
from ts_forecasting_lab.backtesting.splitter import (
    BacktestConfig,
)
from ts_forecasting_lab.evaluation.runner import (
    evaluate_forecasts,
)



