import numpy as np
import pandas as pd
import pytest 

from ts_forecasting_lab.comparison.runner import (
    ComparisonResults,
    compare_forecasts,
)

from ts_forecasting_lab.data.dataset import ForecastDataset
from ts_forecasting_lab.backtesting.splitter import BacktestConfig
from ts_forecasting_lab.backtesting.runner import run_backtest

from ts_forecasting_lab.models.statistical.naive import (
    SeasonalNaiveForecaster,
)
from ts_forecasting_lab.models.statistical.mean import (
    MeanForecaster,
)


# Create the test data helper
def make_comparison_forecasts() -> pd.DataFrame:

    records = []

    for model_id, run_id, predictions in [
        ("seasonal_naive", "run_01", [9.0, 9.0, 9.0]),
        ("mean", "run_02", [4.5, 4.5, 4.5]),
    ]: 
        for horizon, (actual, prediction) in enumerate(
            zip([10.0, 11.0, 12.0], predictions),
            start=1
        ):

            records.append(
                {
                    "run_id": run_id,
                    "model_id": model_id,
                    "series_id": "series_01",
                    "fold_id": 1,
                    "forecast_origin": pd.Timestamp(
                        "2026-01-10"
                    ),
                    "target_timestamp":(
                        pd.Timestamp("2026-01-10")
                        + pd.Timedelta(days=horizon )
                    ), 
                    "horizon": horizon,
                    "y_true": actual,
                    "y_pred": prediction,
                    "fit_status": "success",
                    "predict_status": "success",
                }
            )

    return pd.DataFrame(records)

# Category A: Output Contract and numerical correctness


# Test the return type
def test_comparison_returns_comparison_results():

    forecasts = make_comparison_forecasts()
    results = compare_forecasts(forecasts)

    assert isinstance(
        results,
        ComparisonResults,
    )


# Test that all five outputs are DataFrames
@pytest.mark.parametrize(
    "attribute",
    [
        "aligned_forecasts",
        "overall",
        "by_fold",
        "by_horizon",
        "leaderboard",
    ],
)
def test_comparison_result_contains_dataframes(
    attribute
):
    forecasts = make_comparison_forecasts()
    results = compare_forecasts(forecasts)

    assert isinstance(
        getattr(results, attribute),
        pd.DataFrame,
    )

# Test the output shapes
@pytest.mark.parametrize(
    "attribute, expected_shape",
    [
        ("aligned_forecasts", (3, 8)),
        ("overall", (2,5)),
        ("by_fold", (2, 6)),
        ("by_horizon", (6, 6)),
        ("leaderboard", (2, 6)),
    ],
)
def test_comparison_output_shapes(
    attribute,
    expected_shape
):
    forecasts = make_comparison_forecasts()
    results = compare_forecasts(forecasts)

    assert(
        getattr(results, attribute).shape == expected_shape
    )


# Test the overall metric columns
def test_comparison_overall_columns():

    forecasts = make_comparison_forecasts()
    results = compare_forecasts(forecasts)

    assert results.overall.columns.tolist() == [
        "mae",
        "mse",
        "rmse",
        "bias",
        "model_id",
    ]


# Test overall numerical correctness
@pytest.mark.parametrize(
    "model_id, expected_metrics",
    [
        (
            "seasonal_naive",
            [
                2.0,
                14.0 / 3.0,
                np.sqrt(14.0 / 3.0),
                -2.0,
            ],
        ),
        (
            "mean",
            [
                6.5,
                128.75 / 3.0,
                np.sqrt(128.75 / 3.0),
                -6.5,
            ],
        ),
    ],
)
def test_comparison_overall_metric_values(
    model_id,
    expected_metrics,
):

    forecasts = make_comparison_forecasts()
    results = compare_forecasts(forecasts)

    actual_metrics = (
        results.overall
        .set_index("model_id")
        .loc[
            model_id,
            ["mae", "mse", "rmse", "bias"],
        ]
        .to_numpy(dtype=float)
    )

    np.testing.assert_allclose(
        actual_metrics,
        expected_metrics,
        rtol=1e-10,
        atol=1e-10,
    )


# Test fold level numerical correctness
def test_comparison_single_fold_metrics():

    forecasts = make_comparison_forecasts()
    results = compare_forecasts(forecasts)

    metric_columns = [
        "mae",
        "mse",
        "rmse",
        "bias",
    ]

    overall = (
        results.overall
        .set_index("model_id")
        .sort_index()
    )

    by_fold = (
        results.by_fold
        .set_index("model_id")
        .sort_index()
    )

    pd.testing.assert_frame_equal(
        overall[metric_columns],
        by_fold[metric_columns]
    )

    assert results.by_fold["fold_id"].tolist() == [
        1,1
    ]


@pytest.mark.parametrize(
        "model_id, expected_mae",
        [
            ("seasonal_naive", [1.0, 2.0, 3.0]),
            ("mean", [5.5, 6.5, 7.5]),
        ],
)
def test_comparison_horizon_metric_values(
    model_id,
    expected_mae,
):
    # Test horizon level correctness

    forecasts = make_comparison_forecasts()
    results = compare_forecasts(forecasts)

    model_metrics = (
        results.by_horizon
        .loc[
            results.by_horizon["model_id"] == model_id
        ]
        .sort_values("horizon")
    )

    assert model_metrics["horizon"].tolist() == [
        1, 2, 3
    ]

    np.testing.assert_allclose(
        model_metrics["mae"].to_numpy(),
        expected_mae,
    )


# Category B : Ranking metrics, deterministic ordering and tied model performance


def test_comparison_default_ranking():
    # Test the default ranking metric

    forecasts = make_comparison_forecasts()
    results = compare_forecasts(forecasts)
    leaderboard = results.leaderboard

    assert leaderboard["model_id"].tolist() == [
        "seasonal_naive",
        "mean",
    ]

    assert leaderboard["rank"].tolist() == [
        1, 2
    ]


@pytest.mark.parametrize(
    "ranking_metric",
    ["mae", "mse", "rmse"],
)
def test_comparison_supported_ranking_metrics(
    ranking_metric,
):
    # Test all supported ranking metrics

    forecasts = make_comparison_forecasts()

    results = compare_forecasts(
        forecasts,
        ranking_metric=ranking_metric
    )

    leaderboard = results.leaderboard

    assert leaderboard[
        ranking_metric
    ].is_monotonic_increasing

    assert leaderboard["rank"].tolist() == [
        1, 2
    ]

    assert leaderboard["model_id"].tolist() == [
        "seasonal_naive",
        "mean",
    ]



@pytest.mark.parametrize(
        "ranking_metric",
        [
            "bias",
            "accuracy",
            "MAE",
            "",
            None,
        ],
)
def test_comparison_rejects_invalid_ranking_metric(
        ranking_metric,
):
    # Test rejection of unsupported ranking metrics

    forecasts = make_comparison_forecasts()

    with pytest.raises(
        ValueError,
        match="Unsupported ranking metric",
    ):
        compare_forecasts(
            forecasts,
            ranking_metric=ranking_metric,
        )

@pytest.mark.parametrize(
    "ranking_metric, expected_winner",
    [
        ("mae", "seasonal_naive"),
        ("mse", "mean"),
        ("rmse", "mean"),
    ],
)
def test_comparison_ranking_depends_on_metric(
    ranking_metric,
    expected_winner,
):
    # Test that selected ranking metric actually matters

    forecasts = make_comparison_forecasts()

    forecasts.loc[
        forecasts["model_id"] == "seasonal_naive",
        "y_pred",
    ] = [10.0, 11.0, 21.0]

    forecasts.loc[
        forecasts["model_id"] == "mean",
        "y_pred",
    ] = [14.0, 15.0, 16.0]

    results = compare_forecasts(
        forecasts,
        ranking_metric=ranking_metric,
    )

    assert (
        results.leaderboard.iloc[0]["model_id"]
        == expected_winner
    )

    assert (
        results.leaderboard.iloc[0]["rank"]
        == 1
    )


def test_comparison_equal_performance_equal_rank():
    # Test tied model performance

    forecasts = make_comparison_forecasts()

    forecasts["y_pred"] = 9.0
    results = compare_forecasts(forecasts)

    assert results.leaderboard["rank"].tolist() == [
        1,1
    ]

    assert results.leaderboard["model_id"].tolist() == [
        "mean",
        "seasonal_naive",
    ]


def test_comparison_competition_ranking():
    # Test competition ranking with three models
    forecasts = make_comparison_forecasts()
    
    third_model = forecasts.loc[
        forecasts["model_id"] == "seasonal_naive",
    ].copy()
    third_model["model_id"] = "third_model"
    third_model["run_id"] = "run_03" 

    combined = pd.concat(
        [forecasts, third_model],
        ignore_index=True
    )

    results = compare_forecasts(combined)

    assert results.leaderboard["rank"].tolist() == [
        1, 1, 3
    ]

    assert results.leaderboard["model_id"].tolist() == [
        "seasonal_naive",
        "third_model",
        "mean",
    ]


def test_comparison_leaderboard_is_deterministic():
    # Test deterministic leaderboard ordering

    forecasts = make_comparison_forecasts()
    forecasts["y_pred"] = 9.0

    shuffled = forecasts.sample(
        frac=1,
        random_state=42,
    ).reset_index(drop=True)

    original_results = compare_forecasts(
        forecasts
    )

    shuffled_results = compare_forecasts(
        shuffled
    )

    pd.testing.assert_frame_equal(
        original_results.leaderboard,
        shuffled_results.leaderboard,
    )
    


# Category C - Invalid Inputs and Immutability

def test_comparison_rejects_empty_forecasts():
    # Test rejection of empty forecasts

    forecasts = make_comparison_forecasts()
    empty_forecasts = forecasts.iloc[0:0]

    with pytest.raises(
        ValueError,
        match="Cannot compare empty forecasts",
    ):
        compare_forecasts(empty_forecasts)


def test_comparison_rejects_single_model():
    # Test rejection of a single model

    forecasts = make_comparison_forecasts()

    single_model = forecasts.loc[
        forecasts["model_id"] == "mean"
    ].copy()

    with pytest.raises(
        ValueError,
        match="at least two distinct models",
    ):
        compare_forecasts(single_model)

def test_comparison_rejects_mismatched_observations():
    # Test rejection of mismatched observations

    forecasts = make_comparison_forecasts()
    forecasts = forecasts.drop(index=5)

    with pytest.raises(
        ValueError,
        match="different forecast observations",
    ):
        compare_forecasts(forecasts)

def test_comparison_rejects_inconsistent_actuals():
    #Test rejection of inconsistent actual values

    forecasts = make_comparison_forecasts()
    forecasts.loc[5, "y_true"] = 99.0

    with pytest.raises(
        ValueError,
        match="inconsistent actual values",
    ):
        compare_forecasts(forecasts)


def test_comparison_rejects_duplicate_records():
    # test rejection of duplicate forecasts records

    forecasts = make_comparison_forecasts()

    duplicate_forecasts = pd.concat(
        [
            forecasts,
            forecasts.iloc[[0]]
        ],
        ignore_index=True,
    )

    with pytest.raises(
        ValueError,
        match="Duplicate forecast records",
    ):
        compare_forecasts(duplicate_forecasts)

def test_comparison_does_not_modify_input():
    # Test input immutability

    forecasts = make_comparison_forecasts()
    original = forecasts.copy(deep=True)
    compare_forecasts(forecasts)
    pd.testing.assert_frame_equal(
        forecasts,
        original,
    )


# Category D - End-to-end backtesting integration

# Creat an integration test fixture
@pytest.fixture
def backtested_forecasts() -> pd.DataFrame:

    data = pd.DataFrame(
        {
            "date": pd.date_range(
                "2026-01-01",
                periods=20,
                freq="D"
            ),
            "sales": list(range(20))
        }
    )

    dataset = ForecastDataset(
        data=data,
        timestamp_col="date",
        target_col="sales",
        frequency="D"
    )

    config = BacktestConfig(
        strategy="expanding",
        initial_train_size=10,
        horizon=3,
        step=3,
        gap=0
    )

    naive_forecasts = run_backtest(
        dataset=dataset,
        config=config,
        model_factory=lambda: SeasonalNaiveForecaster(
            season_length=1
        ),
        run_id="naive_run",
    )

    mean_forecasts = run_backtest(
        dataset=dataset,
        config=config,
        model_factory=MeanForecaster,
        run_id="mean_run",
    )

    return pd.concat(
        [naive_forecasts, mean_forecasts],
        ignore_index=True,
    )


def test_comparison_backtesting_output_shapes(
    backtested_forecasts,
):
    # Test integration output shapes

    assert backtested_forecasts.shape == (18, 11)

    results = compare_forecasts(
        backtested_forecasts
    )

    assert results.aligned_forecasts.shape == (9,8)
    assert results.overall.shape == (2, 5)
    assert results.by_fold.shape == (6, 6)
    assert results.by_horizon.shape == (6,6)
    assert results.leaderboard.shape == (2, 6)


def test_comparison_backtesting_aligned_values(
        backtested_forecasts,
):
    # Test aligned forecast values

    results = compare_forecasts(
        backtested_forecasts
    )

    aligned = results.aligned_forecasts

    np.testing.assert_allclose(
        aligned["y_true"].to_numpy(),
        list(range(10,19)),
    )

    np.testing.assert_allclose(
        aligned["y_pred__seasonal_naive"].to_numpy(),
        [9.0] * 3 + [12.0] * 3 + [15.0] * 3,
    )

    np.testing.assert_allclose(
        aligned["y_pred__mean"].to_numpy(),
        [4.5] * 3 + [6.0] * 3 + [7.5] * 3,
    )

    assert not aligned.isna().any().any()


@pytest.mark.parametrize(
        "model_id, expected_metrics",
        [
            (
                "seasonal_naive",
                [
                    2.0,
                    14.0 / 3.0,
                    np.sqrt(14.0 / 3.0),
                    -2.0
                ],
            ),
            (
                "mean",
                [
                    8.0,
                    595.5 / 9.0,
                    np.sqrt(595.5 / 9.0),
                    -8.0,
                ],
            ),
        ],
)
def test_comparison_backtesting_overall_metrics(
    backtested_forecasts,
    model_id,
    expected_metrics,
):
    # Test Overall numerical correctness

    results = compare_forecasts(
        backtested_forecasts
    )

    actual_metrics = (
        results.overall
        .set_index("model_id")
        .loc[
            model_id,
            ["mae", "mse", "rmse", "bias"],
        ]
        .to_numpy(dtype=float)
    )

    np.testing.assert_allclose(
        actual_metrics,
        expected_metrics,
        rtol=1e-10,
        atol=1e-10,
    )



@pytest.mark.parametrize(
    "model_id, expected_mae",
    [
        ("seasonal_naive", [2.0, 2.0, 2.0]),
        ("mean", [6.5, 8.0, 9.5]),
    ],
)
def test_comparison_backtesting_fold_metrics(
    backtested_forecasts,
    model_id,
    expected_mae,
):
    # Test fold level performance

    results = compare_forecasts(
        backtested_forecasts
    )

    model_metrics = (
        results.by_fold
        .loc[
            results.by_fold["model_id"] == model_id
        ]
        .sort_values("fold_id")
    )

    assert model_metrics["fold_id"].tolist() == [
        1, 2, 3
    ]

    np.testing.assert_allclose(
        model_metrics["mae"].to_numpy(),
        expected_mae,
    )




@pytest.mark.parametrize(
        "model_id, expected_mae",
        [
            ("seasonal_naive", [1.0, 2.0, 3.0]),
            ("mean", [7.0, 8.0, 9.0]),
        ],
)
def test_comparison_backtesting_horizon_metrics(
    backtested_forecasts,
    model_id,
    expected_mae,
):
    # test horizon level performace

    results = compare_forecasts(
        backtested_forecasts
    )

    model_metrics = (
        results.by_horizon
        .loc[
            results.by_horizon["model_id"] == model_id
        ]
        .sort_values("horizon")
    )

    assert model_metrics["horizon"].tolist() == [
        1, 2, 3
    ]

    np.testing.assert_allclose(
        model_metrics["mae"].to_numpy(),
        expected_mae,
    )


def test_comparison_backtesting_leaderboard(
        backtested_forecasts,
):

    results = compare_forecasts(
        backtested_forecasts
    )

    leaderboard = results.leaderboard

    assert leaderboard["model_id"].tolist() == [
        "seasonal_naive",
        "mean",
    ]

    assert leaderboard["rank"].tolist() == [
        1, 2
    ]

    np.testing.assert_allclose(
        leaderboard["mae"].to_numpy(),
        [2.0, 8.0],
    )





