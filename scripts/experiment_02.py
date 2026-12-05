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
from ts_forecasting_lab.backtesting.runner import (
    run_backtest,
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

    # MeanForecaster: Class that can be called to create an instance
    # MeanForecaster(): An existing model instance
    # lambda: MeanForecaster(): Function that creates a new model instance. 

    # 4. Execute the Backtesting experiments. Run and evaluate each model.

    forecast_frames = []
    evaluation_frames = []

    for model_id, model_factory in model_factories.items():

        print(f"\nRunning model: {model_id}")

        run_id = uuid4().hex

        forecasts = run_backtest(
            dataset=dataset,
            config=config,
            model_factory=model_factory,
            run_id=run_id, 
        )

        evaluation = evaluate_forecasts(forecasts)

        forecast_frames.append(forecasts)
        overall_metrics = evaluation.overall.copy()
        overall_metrics["model_id"] = model_id
        evaluation_frames.append(overall_metrics)


    # Combine and display results
    # 5. Combine forecast observations

    combined_forecasts = pd.concat(
        forecast_frames,
        ignore_index=True,
    )

    # 6. Combine Evaluation Metrics

    comparison = pd.concat(
        evaluation_frames,
        ignore_index=True,
    )

    comparison = comparison[
        [
            "model_id",
            "mae",
            "mse",
            "rmse",
            "bias",
        ]
    ]

    comparison = comparison.sort_values(
        by="mae"
    ).reset_index(drop=True)

    # 7. Display forecast observations.

    print("\nCombined forecast observations:")

    print(
        combined_forecasts[
            [
                "model_id",
                "fold_id",
                "target_timestamp",
                "horizon",
                "y_true",
                "y_pred",
            ]
        ].to_string(index=False)
    )

    print(
        "\nTotal forecast observations:",
        len(combined_forecasts),
    )

    # 8. Display Model Comparison

    print("\nModel Comparison:")

    print(
        comparison.to_string(
            index=False,
            float_format= lambda value: f"{value:.4f}"
        )
    )


# Script Entry Point
if __name__ == "__main__":
    main()


