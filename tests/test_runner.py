"""
    Tests for single-series backtesting execution and alignment.
"""

import pandas as pd
import pytest
import gc
import weakref 

from ts_forecasting_lab.backtesting.runner import run_backtest, RESULT_COLUMNS
from ts_forecasting_lab.backtesting.splitter import BacktestConfig
from ts_forecasting_lab.data.dataset import ForecastDataset
from ts_forecasting_lab.models.statistical.naive import SeasonalNaiveForecaster
from ts_forecasting_lab.evaluation.runner import evaluate_forecasts

def make_dataset(n=20):
    return ForecastDataset(
        pd.DataFrame(
            {
                "date": pd.date_range("2026-01-01", periods=n, freq="D"),
                "sales": list(range(n))
            }
        ),
        timestamp_col="date", target_col="sales", frequency="D",
    )

def factory():
    return SeasonalNaiveForecaster(season_length=1)

def test_result_contract_and_fold_count():
    result = run_backtest(
        make_dataset(), 
        BacktestConfig("expanding", 10, 3, step=3),
        factory,
        run_id="demo"
    )
    assert list(result.columns) == RESULT_COLUMNS
    assert len(result) == 9
    assert result.fold_id.tolist() == [1] * 3 + [2] * 3 + [3] * 3
    assert result.run_id.eq("demo").all()
    assert result.fit_status.eq("success").all()

def test_golden_naive_forecast_and_actuals():
    result = run_backtest(
        make_dataset(13),
        BacktestConfig("expanding", 10, 3),
        factory,
        run_id="golden"
    )
    assert result.y_true.tolist() == [10, 11, 12]
    assert result.y_pred.tolist() == [9, 9, 9]
    assert result.horizon.tolist() == [1, 2, 3]
    assert result.target_timestamp.tolist() == list(pd.date_range("2026-01-11", periods=3))


def test_gap_requests_extra_prediction_steps():
    result = run_backtest(
        make_dataset(15),
        BacktestConfig("expanding", 10, 3, gap=2),
        factory
    )
    first = result[result.fold_id == 1]
    assert first.horizon.tolist() == [3, 4, 5]
    assert first.y_true.tolist() == [12, 13, 14]
    assert first.y_pred.tolist() == [9, 9, 9]

def test_sliding_window_golden():
    result = run_backtest(
        make_dataset(),
        BacktestConfig("sliding", 10, 3, step=3, window_size=10),
        factory
    )
    assert result.groupby("fold_id").y_pred.first().tolist() == [9, 12, 15]

def test_dataset_is_not_mutated():
    dataset = make_dataset()
    before = dataset.data
    run_backtest(
        dataset,
        BacktestConfig("expanding", 10, 3),
        factory
    )
    pd.testing.assert_frame_equal(dataset.data, before)


def test_rejects_invalid_factory_result():
    with pytest.raises(TypeError, match="BaseForecaster"):
        run_backtest(
            make_dataset(),
            BacktestConfig("expanding", 10, 3),
            lambda: object()
        )

def test_rejects_reused_model():
    shared = SeasonalNaiveForecaster(season_length=1)
    with pytest.raises(ValueError, match="unfitted|fresh"):
        run_backtest(
            make_dataset(),
            BacktestConfig("expanding", 10, 3, step=3),
            lambda: shared
        )

def test_rejects_empty_run_id():
    with pytest.raises(ValueError, match="run_id"):
        run_backtest(
            make_dataset(), 
            BacktestConfig("expanding", 10, 3), 
            factory, 
            run_id=" "
        )

def test_single_series_identifier_is_populated():
    """Single-series backtesting must emit a valid series identifier."""
    result = run_backtest(
        make_dataset(),
        BacktestConfig("expanding", 10, 3, step=3),
        factory,
        run_id="series_id_test",
    )

    assert result["series_id"].notna().all()
    assert result["series_id"].eq("series_01").all()


def test_backtesting_output_can_be_evaluated():
    """Backtesting output must satisfy the evaluation input contract."""
    forecasts = run_backtest(
        make_dataset(),
        BacktestConfig("expanding", 10, 3, step=3),
        factory,
        run_id="integration_test",
    )

    evaluation = evaluate_forecasts(forecasts)

    assert evaluation.overall.loc[0, "mae"] == pytest.approx(2.0)
    assert evaluation.overall.loc[0, "rmse"] == pytest.approx(
        (14 / 3) ** 0.5
    )

def test_fresh_models_across_many_folds():
    """Fresh model instances must be accepted across many folds."""

    dataset = make_dataset(100)

    config = BacktestConfig(
        strategy="expanding",
        initial_train_size=10,
        horizon=3,
        step=1,
    )

    result = run_backtest(
        dataset,
        config,
        factory,
    )

    assert result["fold_id"].nunique() == 88
    assert len(result) == 264 

def test_rejects_reused_model_with_reset_state():
    """Resetting fitted state must not bypass identity validation."""

    shared_model = SeasonalNaiveForecaster(
        season_length=1
    )

    def reused_factory():
        shared_model.is_fitted = False
        return shared_model

    with pytest.raises(
        ValueError,
        match="fresh model per fold",
    ):
        run_backtest(
            make_dataset(),
            BacktestConfig(
                strategy="expanding",
                initial_train_size=10,
                horizon=3,
                step=3,
            ), 
            reused_factory,
        )


def test_runner_does_not_retain_previous_mocels():
    """Previous fold models must be eligible for garbage collection."""

    references = []

    def tracked_factory():

        gc.collect()

        if len(references) >= 2:
            assert references[-2]() is None 

        model = SeasonalNaiveForecaster(
            season_length=1
        )

        references.append(
            weakref.ref(model)
        )

        return model 

    result = run_backtest(
        make_dataset(),
        BacktestConfig(
            strategy="expanding",
            initial_train_size=10,
            horizon=3,
            step=3,
        ),
        tracked_factory,
    )

    assert result["fold_id"].nunique() == 3

    gc.collect()

    assert all(
        reference() is None
        for reference in references
    )


    
    