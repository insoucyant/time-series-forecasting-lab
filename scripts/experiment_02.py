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


def main() -> None:

    # 1. Create a common dataset

    data = pd.DataFrame(
        {
            "date": pd.date_range(
                "2026-01-01",
                periods=20,
                freq="D",
            ), 
            "sales": list(range(20)),
        }
    )

    dataset = ForecastDataset(
        data=data,
        timestamp_col="date",
        target_col="sales",
        frequency="D"
    )

    # 2. Define a common backtesting protocol

    config = BacktestConfig(
        strategy="expanding",
        initial_train_size=10,
        horizon=3,
        step=3,
        gap=0,
    )

    # 3. Define model factories. Define the models to be compared.

    model_factories = {
        "seasonal_naive": lambda: SeasonalNaiveForecaster(
            season_length=1
        ),
        "mean": MeanForecaster,
    }

    

