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
def valid_experiment_config() -> dict:
    """Return a valid experiment configuration dictionary."""

    return {
        "schema_version": "1.0",
        "experiment": {
            "name": "baseline_comparison",
            "description": "Compare baseline models.",
        },
        "dataset": {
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
        "models": [
            {
                "id": "seasonal_naive",
                "parameters": {
                    "season_length": 1,
                },
            },
            {
                "id": "mean",
                "parameters": {},
            },
        ],
        "backtesting": {
            "strategy": "expanding",
            "initial_train_size": 10,
            "horizon": 3,
            "step": 3,
            "gap": 0,
        },
        "evaluation": {
            "metrics": [
                "mae",
                "mse",
                "rmse",
                "bias",
            ],
            "ranking_metric": "mae",
        },
        "reproducibility": {
            "random_seed": 42,
        },
        "tracking": {
            "artifact_root": "artifacts",
            "enabled": True,
        },
    }

#********************************************************************
# Category A tests: valid Configuration and Defaults
#********************************************************************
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


# The following test verifies 'hierarchical schema composition'
# We are checking not only the values but also whether Pydantic has constructed the correct 
# nested object types.
def test_valid_complete_experiment_config(
        valid_experiment_config,
):
    # Complete configuration schema

    config = ExperimentConfig.model_validate(
        valid_experiment_config
    )

    assert isinstance(config, ExperimentConfig)

    assert config.schema_version == "1.0"

    assert isinstance(config.experiment, ExperimentSpec)
    assert isinstance(config.dataset, DatasetSpec)
    assert isinstance(config.backtesting, BacktestingSpec)
    assert isinstance(config.evaluation, EvaluationSpec)
    assert isinstance(
        config.reproducibility,
        ReproducibilitySpec,
    )
    assert isinstance(config.tracking, TrackingSpec)

    assert len(config.models) == 2

    assert all(
        isinstance(model, ModelSpec)
        for model in config.models
    )

    assert config.experiment.name == "baseline_comparison"
    assert config.dataset.id == "synthetic_daily"
    assert config.backtesting.horizon == 3
    assert config.evaluation.ranking_metric == "mae"
    assert config.reproducibility.random_seed == 42

    assert [model.id for model in config.models] == [
        "seasonal_naive",
        "mean",
    ]


#********************************************************************
""" 
Category B tests: Required Fields, Types and Structural validation
---------------------------------------------------------------------
| Validation Level | Examples of an Invalid Input |
---------------------------------------------------
| Structural Validation | 'models' supplied as dictionary instead of list |
| Required field validation | 'horizon' omitted |
| Type Validation | "10" supplied instead of integet 10 |
| Unknown field Validation | 'horzion' instead of 'horizon' |
| Constraint Validation | horizon = -1 | Catgeory C
| Cross-field Validation | Ranking metric absent from evaluation metrics | 
| Domain Validation | Sliding window size incompatible with initial training size | Ctaegory D
"""
#********************************************************************

@pytest.mark.parametrize(
        "field_name",
        [
            "schema_version",
            "experiment",
            "dataset",
            "models",
            "backtesting",
            "evaluation",
            "reproducibility",
            "tracking",
        ],
)
def test_missing_required_root_field(
    valid_experiment_config,
    field_name,
):
    # Missing required root field

    del valid_experiment_config[field_name]

    with pytest.raises(ValidationError) as exc_info: 
        # Capture the exception to inspect its contents
        # Pydantic provides structured error information
        #ExceptionInspection #StructuredErrorReporting #PreciseAssertions
        ExperimentConfig.model_validate(
            valid_experiment_config
        )

    errors = exc_info.value.errors()

    assert any(
        error["type"] == "missing"
        and error["loc"] == (field_name,)
        for error in errors
    )





# The **hierarchical error location*
# To identify precisely where a validation failure occurs within a nested configuration
@pytest.mark.parametrize(
        "section, field_name",
        [
            ("experiment", "name"),
            ("dataset", "id"),
            ("dataset", "source"),
            ("dataset", "frequency"),
            ("dataset", "timestamp_col"),
            ("dataset", "target_col"),
            ("backtesting", "strategy"),
            ("backtesting", "initial_train_size"),
            ("backtesting", "horizon"),
            ("evaluation", "metrics"),
        ],
)
def test_missing_required_nested_field(
    valid_experiment_config,
    section,
    field_name,
):
    del valid_experiment_config[section][field_name]

    with pytest.raises(ValidationError) as exc_info:

        ExperimentConfig.model_validate(
            valid_experiment_config
        )

        errors = exc_info.value.errors()

        assert any(
            error["type"] == "missing"
            and error.loc == (section, field_name)
            for error in errors
        )



def test_missing_model_identifier(
        valid_experiment_config,
):
    # 

    del valid_experiment_config["models"][0]["id"]

    with pytest.raises(ValidationError) as exc_info:

        ExperimentConfig.model_validate(
            valid_experiment_config
        )

        errors = exc_info.value.errors()

        assert any(
            error["type"] == "missing"
            and error["loc"] == ("models", 0 , "id")
            for error in errors
        )


# The following verfies teh inherited validation policy: extra="forbid"
def test_unknown_root_field(
        valid_experiment_config,
):
    valid_experiment_config["unexpected"] = True

    with pytest.raises(ValidationError) as exc_info:

        ExperimentConfig.model_validate(
            valid_experiment_config
        )

    errors = exc_info.value.errors()

    assert any(
        error["type"] == "extra_forbidden"
        and error["loc"] == ("unexpected",)
        for error in errors
    )


# The following verifies that our common validation policy applies consistently across nested schemas
@pytest.mark.parametrize(
    "section",
    [
        "experiment",
        "dataset",
        "backtesting",
        "evaluation",
        "reproducibility",
        "tracking",
    ],
)
def test_unknown_nested_field(
    valid_experiment_config,
    section,
):
    valid_experiment_config[section]["unexpected"] = True 

    with pytest.raises(ValidationError) as exc_info:

        ExperimentConfig.model_validate(
            valid_experiment_config
        )

    errors = exc_info.value.errors()

    assert any(
        error["type"] == "extra_forbidden"
        and error["loc"] == (section, "unexpected")
        for error in errors
    )


@pytest.mark.parametrize(
        "invalid_value",
        [
            "10",
            10.0,
            True,
            None,
        ],
)
def test_backtesting_strict_integer_validation(
    invalid_value
):

    with pytest.raises(ValidationError) as exc_info:

        BacktestingSpec(
            strategy="expanding",
            initial_train_size=invalid_value,
            horizon=3
        )

    errors = exc_info.value.errors()

    assert any(
        error["type"] == "int_type"
        and error["loc"] == ("initial_train_size",)
        for error in errors
    )
# Although Python treats bool as a subclass of int, 
# Pydantic's strict integer validation rejects Boolean values.




#Invalid structural types
@pytest.mark.parametrize(
    "field_name, invalid_value, error_type",
    [
        ("models", {}, "list_type"),
        ("models", "mean", "list_type"),
        ("dataset", [], "model_type"),
        ("backtesting", [], "model_type"),
        ("evaluation", "mae", "model_type"),
    ],
)
def test_invalid_root_structure(
    valid_experiment_config,
    field_name,
    invalid_value,
    error_type,
):
    # test whether the overall **configuration hierarchy** conforms to our declared schema.

    valid_experiment_config[field_name] = invalid_value

    with pytest.raises(ValidationError) as exc_info:

        ExperimentConfig.model_validate(
            valid_experiment_config
        )

    errors = exc_info.value.errors()

    assert any(
        error["type"] == error_type
        and error["loc"] == (field_name,)
        for error in errors
    )
# **Type Coercion**: Automatically converting a value from one type into another.
# **Strict Type Validation**: Rejecting values that do not conform to teh required type rtaher than coercing them.
# **Negative Testing**: Verifycing that a system correctly rejects invalid inputs.
# **Precise Assertion**: An assertion that verifies the specific expected behaviour or failure rather than a broad outcome.
# **Parametrized Testing**: Executing the same logic independently with multiple sets of input values.
# **Data driven Testing**:Separating test inputs from test logic so that multiple cases can reuse teh same logic.
# **Exception Inspection**: Examining teh contents and attributes of a captured exception.
# **Structured Error Reporting**: Representing errors using machine-readable fields such as type, location and message.
# **Hierarchy Error Location**: A path identifying the exact location of an error wthin nested data.
# **Boundary Value Analysis** Testin values at and immediately around teh limits of an acceptable input domain.
#********************************************************************
# Category C tests: Constraints and Boundary Values
#********************************************************************
# C1. Invalid Experiment Identifiers
# This verifies both the minimum length constraint and the allowed character pattern.
# Restricting identifiers also contributes to defensive programming becuase experiment names 
# will eventually become components of artifact directory path.
@pytest.mark.parametrize(
    "invalid_name",
    [
        "",
        "baseline comparison",
        "../outside",
        "experiment/run",
        "experiment@1",
    ],
)
def test_invalid_experiment_identifier(
    invalid_name,
):
    with pytest.raises(ValidationError) as exc_info:

        ExperimentSpec(name=invalid_name)

    errors = exc_info.value.errors()
    assert any(
        error["loc"] == ("name",)
        and error["type"] in (
            "string_too_short",
            "string_pattern_mismatch",
        )
        for error in errors
    )


# C2: Valid Experiment Identifiers
# We must also verify that the schema does not become unnecessarily restrictive
# "a" represents the minimum permittes string length. This is **Positive Boundary Testing**.
@pytest.mark.parametrize(
    "valid_name",
    [
        "a",
        "baseline_comparison",
        "experiment-01",
        "Experiemt2026",
        "123",
    ],
)
def test_valid_experiment_identifier(
    valid_name
):
    spec = ExperimentSpec(name=valid_name)

    assert spec.name == valid_name


# C3: Unsupported DataSet Source
# Our dataset scheam declares:- source: Literal["synthetic", "csv"]
# This creates a closed set of permissable values.
# The technical concept here is a **Closed Value Domain**.
# The schema explicitly enumerates permitted values rather than accepting arbitrary strings.
@pytest.mark.parametrize(
    "invalid_source",
    [
        "database",
        "SYNTHETIC",
        "",
    ],
)
def test_invalid_dataset_source(
    invalid_source,
):
    with pytest.raises(ValidationError) as exc_info:

        DatasetSpec(
            id="synthetic_daily",
            source=invalid_source,
            frequency="D",
            timestamp_col="date",
            target_col="sales",
        )

        errors = exc_info.value.errors()

        assert any(
            error["loc"] == ("source",)
            and error["type"] == "literal_error" 
            for error in errors
        )

# C4: Invalid Numerical Backtetsing Constraints
@pytest.mark.parametrize(
    "field_name, invalid_value, error_type",
    [
        ("initial_train_size", 0, "greater_than"),
        ("initial_train_size", -1, "greater_than"),
        ("horizon", 0, "greater_than"),
        ("horizon", -1, "greater_than"),
        ("step", 0, "greater_than"),
        ("step", -1, "greater_than"),
        ("gap", -1, "greater_than_equal"),
        ("window_size", 0, "greater_than"),
        ("window_size", -1, "greater_than"),
    ],
)
def test_valid_backtesting_constraints(
    field_name,
    invalid_value,
    error_type,
):  
    #1. We construct a known good input
    parameters = {
        "strategy": "expanding",
        "intial_train_size": 10,
        "horizon": 3,
        "step": 1,
        "gap": 0,
        "window_size": None,
    }

    #2.Then we deliberately introduce exactly one invalid value.
    # **Single Variable Perturbation** Helps us attribute validation failure to a specific change.
    parameters[field_name] = invalid_value 

    with pytest.raises(ValidationError) as exc_info:

        # **Keyword Argument Unpacking**
        BacktestingSpec(**parameters) #3. We unpack the dictionary into keyword arguments.

    errors = exc_info.value.errors()
    print(errors)

    assert any(
        error["loc"] == (field_name,)
        and error["type"] == error_type
        for error in errors
    )
# (field_name) is a str Python type
# (field_name, ) is a tuple Python type


# C5: Minimum Valid Backtesting Values
def test_minimum_valid_backtesting_values():

    spec = BacktestingSpec(
        strategy="expanding",
        initial_train_size=1,
        horizon=1,
        step=1,
        gap=0,
    )

    assert spec.initial_train_size == 1
    assert spec.horizon == 1
    assert spec.step == 1
    assert spec.gap == 0


# C6: Random Seed Boundaries

@pytest.mark.parametrize(
    "seed, is_valid",
    [
        (-1, False),
        (0, True),
        (1, True),
    ],
)
def test_random_seed_boundary(
    seed,
    is_valid,
):

    if is_valid:

        spec = ReproducibilitySpec(
            random_seed=seed,
        )

        assert spec.random_seed == seed

    else:

        with pytest.raises(ValidationError) as exc_info:

            ReproducibilitySpec(
                random_seed=seed,
            )

        assert any(
            error["loc"] == ("random_seed",)
            and error["type"] == "greater_than_equal"
            for error in exc_info.value.errors()
        )

# C7: Unsupported Schema Version

@pytest.mark.parametrize(
    "invalid_version",
    [
        "0.9",
        "1.1",
        "2.0",
        "",
    ],
)
def test_unsupported_schema_version(
    valid_experiment_config,
    invalid_version,
):

    valid_experiment_config[
        "schema_version"
    ] = invalid_version

    with pytest.raises(ValidationError) as exc_info:

        ExperimentConfig.model_validate(
            valid_experiment_config
        )

    assert any(
        error["loc"] == ("schema_version",)
        and error["type"] == "literal_error"
        for error in exc_info.value.errors()
    )
#********************************************************************
# Category D tests: Cross-field and domain validation
#********************************************************************
"""
| Concept | Meaning |
|---|---|
| Local Validity | An individual field satisfies its constraints. |
| Global Consistency | All relevant fields collectively satisfy the system's rules. |
| Domain Invariant | A condtion that must hold for a valid domain object. |
| Semantic Validation | Checking the meaning and relationships of values, beyond their type and structure.|
| Constraint Delegation |  Assigning validation responsibility to the component that owns teh underlying rule. |
| Single Source of Truth | Maintaining an authoratative definition of a business or domain rule. |
"""


# D1: Invalid Backtetsing relationships
@pytest.mark.parametrize(
    "strategy, window_size",
    [
        ("sliding", None),
        ("sliding", 5),
        ("sliding", 15),
        ("expanding", 10),
    ],
)
def test_invalid_backtesting_relationships(
    strategy,
    window_size,
):

    with pytest.raises(ValidationError) as exc_info:

        BacktestingSpec(
            strategy=strategy,
            initial_train_size=10,
            horizon=3,
            window_size=window_size,
        )

    assert any(
        error["loc"] == ()
        and error["type"] == "value_error"
        for error in exc_info.value.errors()
    )


# D2. Valid Sliding Window Configuration
def test_valid_sliding_backtesting_spec():

    spec = BacktestingSpec(
        strategy="sliding",
        initial_train_size=10,
        horizon=3,
        step=2,
        window_size=10,
    )

    result = spec.to_backtest_config()

    assert isinstance(result, BacktestConfig)
    assert result.strategy=="sliding"
    assert result.initial_train_size==10
    assert result.horizon==3
    assert result.step==2
    assert result.window_size==10

# D3: Duplicate DataSet Column Names
@pytest.mark.parametrize(
    "timestamp_col, target_col, series_id_col",
    [
        ("date","date", None),
        ("date", "sales", "date"),
        ("date", "sales", "sales"),
        ("date", "date", "date"),
    ],
)
def test_duplicate_dataset_columns(
    timestamp_col,
    target_col,
    series_id_col,
):
    with pytest.raises(
        ValidationError,
        match="Dataset column names must be distinct",
    ):

        DatasetSpec(
            id="syththetic_daily",
            source="synthetic",
            frequency="D",
            timestamp_col=timestamp_col,
            target_col=target_col,
            series_id_col=series_id_col,
        )

# D4: Blank Dataset Column Names
@pytest.mark.parametrize(
    "field_name",
    [
        "timestamp_col",
        "target_col",
        "series_id_col",
    ],
)
def test_blank_dataset_column_names(
    field_name,
):
    parameters = {
        "id": "synthetic_daily",
        "source": "synthetic",
        "frequency": "D",
        "timestamp_col": "date",
        "target_col": "sales",
        "series_id_col": "series",
    }

    parameters[field_name] = "   "

    with pytest.raises(
        ValidationError,
        match="Dataset column names must not be blank",
    ):
        DatasetSpec(**parameters)
# **Synctactic Valididty** vs **Semantic Validity**

# D5: Duplicate Evaluation Metrics
def test_duplicate_evaluation_metrics():

    with pytest.raises(
        ValidationError,
        match="Evaluation metrics must be unique"
    ):
        EvaluationSpec(
            metrics=["mae", "rmse", "mae"],
            ranking_metric="mae",
        )

# D6: Ranking metric not included in evaluation metric
@pytest.mark.parametrize(
        "metrics, ranking_metric",
        [
            (["mae"], "rmse"),
            (["rmse"],"mae"),
            (["bias"],"mse"),
        ],
)
def test_ranking_metric_not_in_metrics(
    metrics,
    ranking_metric,
):
    with pytest.raises(
        ValidationError,
        match="Ranking metric must be included",
    ):
        EvaluationSpec(
            metrics=metrics,
            ranking_metric=ranking_metric,
        )
# Membership Constraint

# D7: Duplicate Model Identifiers
def test_duplicate_model_identifiers(
        valid_experiment_config,
):
    valid_experiment_config["models"][1]["id"] = (
        valid_experiment_config["models"][0]["id"]
    )

    with pytest.raises(
        ValidationError,
        match="Model identifiers must be unique",
    ):
        ExperimentConfig.model_validate(
            valid_experiment_config
        )
# Idenitity Integrity is tested above.   

# D8: Insufficient Models for Comparison

@pytest.mark.parametrize(
    "model_count",
    [0,1],
)   
def test_insufficient_models_for_comparison(
    valid_experiment_config,
    model_count,
):
    valid_experiment_config["models"] = (
        valid_experiment_config["models"][:model_count]
    )

    with pytest.raises(ValidationError) as exc_info:
        ExperimentConfig.model_validate(
            valid_experiment_config
        )

    errors = exc_info.value.errors()

    assert any(
        error["loc"] == ("models",)
        and error["type"] == "too_short"
        for error in errors
    )

# **Fault Isolation**: Identifying the specific component responsible for a failure
# **Validation Delegation**: One component relying on another to enforce domain rules.
# **Layer-wise Debugging**: Independently verifyng components before investigating their interactions.
# **Silent Failure**: An invalid inout being accepted without an appropriate error.
#********************************************************************
# Category E tests: Reader and filesystem errors
#********************************************************************


#********************************************************************
# Category F tests: End-to-end configuration loading
#********************************************************************


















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