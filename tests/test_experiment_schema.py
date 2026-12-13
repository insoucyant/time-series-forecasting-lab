"""Tests for experiment configuration schemas."""


import pytest 

from pydantic import ValidationError

from ts_forecasting_lab.config.experiment_schema import (
    ExperimentSpec, 
    DatasetSpec,
    ModelSpec,
    BacktestingSpec,
    EvaluationSpec,
    ReproducibilitySpec,
    TrackingSpec,
    ExperimentConfig,
)


from ts_forecasting_lab.backtesting.splitter import (
    BacktestConfig,
)


# Create a Reusbale Fixture

@pytest.fixture
def valid_experiemt_config() -> dict:
    """Return  a valid experiment configuration dictionary."""

    return {
        "schema_version":{},
        "experiment":{},
        "dataset":{
            "id": "synthetic_daily",
            "source": "synthetic",
            "frequency": "D",
            "timestamp_col": "date",
            "target_col": "sales",
            "series_id_col": None,
            "parameters": {
                "start_date": "2026-01-01",
                "periods": 20,
                "pattern": "linear",
                "start_value": 0,
                "increment": 1,
            },
        },
        "models":{
            {
                "id": "seasonal_naive",
                "parameters": {
                    "season_length": 1
                },
            },
            {
                "id": "mean",
                "parameters": {},
            }
        },
        "backtesting":{
            "strategy": "expanding",
            "initial_train_size": 10,
            "horizon": 3,
            "step": 3,
            "gap": 0,
        },
        "evaluation":{
            "metrics": [
                "mae",
                "mse",
                "rmse",
                "bias",
            ],
            "ranking_metric": "mae",
        },
        "reproducibility":{
            "random_seed": 42,
        },
        "tracking":{
            "artifact_root": "artifacts",
            "enabled": True, 
        },
    }


def test_valid_experiment_spec():
    # Valid Experiment Specification 

    spec = ExperimentSpec(
        name="baseline_comparison",
        description="Baseline experiment",
    )

    assert spec.name == "baseline_comparison"
    assert spec.description == "Baseline experiment"


def test_experiment_description_default():
    # Default experiment description
    spec = ExperimentSpec(
        name="baseline_comparison",
    )

    assert spec.description == ""

def test_valid_dataset_spec():
    # Valid dataset specification

    spec = DatasetSpec(
        id="synthetic_daily",
        source="synthetic",
        frequency="D",
        timestamp_col="date",
        target_col="sales",
        parameters={"periods": 20},
    )

    assert spec.id == "synthetic_daily"
    assert spec.source == "synthetic"
    assert spec.frequency == "D"
    assert spec.timestamp_col == "date"
    assert spec.target_col == "sales"
    assert spec.parameters == {"periods": 20}

def test_dataset_default_values():
    # Dataset Default Values

    spec = DatasetSpec(
        id="synthetic_daily",
        source="synthetic",
        frequency="D",
        timestamp_col="date",
        target_col="sales"
    )

    assert spec.series_id_col is None
    assert spec.parameters == {}

def test_valid_model_spec():
    # Valid Model Specifcation

    spec = ModelSpec(
        id="seasonal_naive",
        parameters={"season_length": 1},
    )

    assert spec.id == "seasonal_naive"
    assert spec.parameters == {"season_length": 1}


def test_model_parameters_are_independent():
    # Model parameters state isolation

    first = ModelSpec(id="mean")
    second = ModelSpec(id="mean")

    first.parameters["example"] = 10

    assert first.parameters == {"example": 10}
    assert second.parameters == {}

def test_backtesting_default_values():

    # Backtesting default values

    spec = BacktestingSpec(
        strategy="expanding",
        initial_train_size=10,
        horizon=3,
    )

    assert spec.step == 1
    assert spec.gap == 0
    assert spec.window_size is None

def test_backtesting_conversion():
    # Conversion to the existing engine contract 
    # Adapter Contract Test
    # We are checking that our configuration representation is correctly converted into tthe 
    # existing domain represenation without losin information.
    # Because BacktestConfig is a dataclass, its generally equality method allows us to comapre
    # the field values of two instances directly.

    spec = BacktestingSpec(
        strategy="expanding",
        initial_train_size=10,
        horizon=3,
        step=3,
        gap=0,
    )

    result = spec.to_backtest_config()

    expected = BacktestConfig(
        strategy="expanding",
        initial_train_size=10,
        horizon=3,
        step=3,
        gap=0,
        window_size=None,
    )

    assert isinstance(result, BacktestConfig)
    assert result == expected


def test_evaluation_default_ranking_metric():

    spec = EvaluationSpec(
        metrics=["mae", "mse", "rmse", "bias"],
    )

    assert spec.ranking_metric == "mae"



def test_reproducibility_default_values():

    # Reproducibility default values

    spec = ReproducibilitySpec()

    assert spec.random_seed == 42

def test_tracking_default_values():
    # Tracking Default Values

    spec = TrackingSpec()

    assert spec.artifact_root == "artifacts"
    assert spec.enabled is True
























# Notes
# Testing 'computational behavior' vs testing 'configuration contracts'
"""
| Testing Catrgory | Question being answered |
|---|---|
| Behavioral Testing | Does the component perform the correct operation? |
| Contract Testing | Does the component honour its declared interface and rules? |
| Positive Testing | Does it accept valid inputs? |
| Negative Testing | Does it reject invalid inputs ? |
| Boundary Value Testing | Does it behave correctly at the limits of accepatble inputs? |
| Default Value Testing | Are omitted optional values initialized correctly? |
| Integration Testing | Do independently implemented components work together? |
Here, contract testing refers to testing our local configuration contract, 
rather than the more specialized consumer-driven contract testing used in distributed systems.
"""