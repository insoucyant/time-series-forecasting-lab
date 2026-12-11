"""Tests for experiment artifact retrieval."""
# Imports
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest 

from ts_forecasting_lab.evaluation.runner import (
    EvaluationResults,
)

from ts_forecasting_lab.tracking.artifact_reader import (
    ExperimentArtifacts,
    load_experiment_artifacts,
)

from ts_forecasting_lab.data.dataset import (
    ForecastDataset,
)

from ts_forecasting_lab.backtesting.splitter import (
    BacktestConfig,
)

from ts_forecasting_lab.backtesting.runner import (
    run_backtest,
)

from ts_forecasting_lab.models.statistical.naive import (
    SeasonalNaiveForecaster,
)

from ts_forecasting_lab.models.statistical.mean import (
    MeanForecaster,
)

from ts_forecasting_lab.evaluation.runner import (
    evaluate_forecasts,
)

from ts_forecasting_lab.tracking.artifact_writer import (
    save_experiment_artifacts,
)


# Create the test fixture
@pytest.fixture
def persisted_artifacts(tmp_path):

    artifact_root = tmp_path / "artifacts"
    experiment_name = "esperiment_01"
    run_id = "run_001"

    artifact_dir = (
        artifact_root
        / "experiments"
        / experiment_name
        / run_id
    )

    artifact_dir.mkdir(parents=True)

    forecasts = pd.DataFrame(
        {
            "run_id": [run_id] * 3,
            "model_id": ["seasonal_naive"] * 3,
            "series_id": ["series_01"] * 3,
            "fold_id": [1, 1, 1], 
            "forecast_origin": pd.to_datetime(
                ["2026-01-10"] * 3
            ),
            "target_timestamp": pd.date_range(
                "2026-01-11",
                periods=3,
                freq="D",
            ),
            "horizon": [1, 2, 3],
            "y_true": [10.0, 11.0, 12.0],
            "y_pred": [9.0, 9.0, 9.0],
            "fit_status": ["success"] * 3,
            "predict_status": ["success"] * 3,
        }
    )

    overall = pd.DataFrame(
        {
            "mae": [2.0],
            "mse": [14.0 / 3.0],
            "rmse": [np.sqrt(14.0 / 3.0)],
            "bias": [-2.0],
        }
    )

    by_fold = overall.assign(fold_id=1)

    by_horizon = pd.DataFrame(
        {
            "mae": [1.0, 2.0, 3.0],
            "mse": [1.0, 4.0, 9.0],
            "rmse": [1.0, 2.0, 3.0],
            "bias": [-1.0, -2.0, -3.0],
            "horizon": [1, 2, 3]
        }
    )

    metadata = {
        "experiment_name": experiment_name,
        "run_id": run_id,
        "model": {
            "model_id": "seasonal_naive",
            "parameters": {
                "season_length": 1,
            },
        },
    }

    forecasts.to_csv(
        artifact_dir / "forecasts.csv",
        index=False,
        )

    overall.to_csv(
        artifact_dir / "metrics_overall.csv",
        index=False,
    )

    by_fold.to_csv(
        artifact_dir / "metrics_by_fold.csv",
        index=False,
    )

    by_horizon.to_csv(
        artifact_dir / "metrics_by_horizon.csv",
        index=False,
    )

    (artifact_dir / "metadata.json").write_text(
        json.dumps(metadata),
        encoding="utf-8", 
    )

    return {
        "artifact_root": artifact_root,
        "experiment_name": experiment_name,
        "run_id": run_id,
        "artifact_dir": artifact_dir,
        "forecasts": forecasts,
        "overall": overall,
        "by_fold": by_fold,
        "by_horizon": by_horizon,
        "metadata": metadata,
    }






#*****************************************************************************
#Create a round-trip integration fixture
#*****************************************************************************
@pytest.fixture(
    params=["seasonal_naive", "mean"]
)
def round_trip_artifacts(
    tmp_path,
    request,
):

    model_id = request.param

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
        frequency="D",
    )

    config = BacktestConfig(
        strategy="expanding",
        initial_train_size=10,
        horizon=3,
        step=3,
        gap=0,
    )

    model_factories = {
        "seasonal_naive": lambda: (
            SeasonalNaiveForecaster(
                season_length=1
            )
        ),
        "mean": MeanForecaster,
    }

    experiment_name = "round_trip_experiment"
    run_id = f"{model_id}_run"

    forecasts = run_backtest(
        dataset=dataset,
        config=config,
        model_factory=model_factories[model_id],
        run_id=run_id,
    )

    evaluation = evaluate_forecasts(
        forecasts
    )

    metadata = {
        "experiment_name": experiment_name,
        "run_id": run_id,
        "model_id": model_id,
        "dataset": {
            "frequency": "D",
            "observations": 20,
        },
        "backtesting": {
            "strategy": "expanding",
            "initial_train_size": 10,
            "horizon": 3,
            "step": 3,
            "gap": 0,
        },
    }

    artifact_root = tmp_path / "artifacts"

    artifact_dir = save_experiment_artifacts(
        artifact_root=artifact_root,
        experiment_name=experiment_name,
        run_id=run_id,
        forecasts=forecasts,
        evaluation=evaluation,
        metadata=metadata,
    )

    return {
        "artifact_root": artifact_root,
        "experiment_name": experiment_name,
        "run_id": run_id,
        "model_id": model_id,
        "artifact_dir": artifact_dir,
        "forecasts": forecasts,
        "evaluation": evaluation,
        "metadata": metadata,
    } 
# Parametrize Fixture -> Seasonal Naive -> Same Integration Tests
# Parametrize Fixture -> Mean Forecaster -> Same Integration Tests
# The model_factories dictionary is a small precursor to the **model registry** which is to be implemnetd.

# Create a reusable loading helper

def load_test_artifacts(
    persisted_artifacts,
) -> ExperimentArtifacts:

    return load_experiment_artifacts(
        artifact_root=persisted_artifacts[
            "artifact_root"
        ],
        experiment_name=persisted_artifacts[
            "experiment_name"
        ],
        run_id=persisted_artifacts["run_id"],
    )

# Why do we need this helper?
# Almost every test will call load_experiment_artifacts() with the same three arguments.
# Rather than repeatedly writing those arguments, we encapsulated the common operation in a helper function.
# This follows the DRY principle while keeping the individual tests focused on their specific assertions.




#***********************************************************
""" Category A: Successful Retrieval """
""" Does the reader return the expected objects and data? """
#***********************************************************
def test_artifact_reader_returns_experiment_artifacts(
    persisted_artifacts,
):
    # Test the return type
    result = load_test_artifacts(
        persisted_artifacts,
    )

    assert isinstance(
        result,
        ExperimentArtifacts,
    )

@pytest.mark.parametrize(
    "attribute, expected_type",
    [
        ("forecasts", pd.DataFrame),
        ("evaluation", EvaluationResults),
        ("metadata", dict),
        ("artifact_dir", Path),
    ],
)
def test_artifact_reader_attribute_types(
    persisted_artifacts,
    attribute,
    expected_type,
):
    # Test the types of returned attributes

    result = load_test_artifacts(
        persisted_artifacts
    )

    assert isinstance(
        getattr(result, attribute),
        expected_type,
    )


def test_artifact_reader_forecast_values(
    persisted_artifacts,
):
    # Test the retrieved forecasts
    result = load_test_artifacts(
        persisted_artifacts
    )

    pd.testing.assert_frame_equal(
        result.forecasts,
        persisted_artifacts["forecasts"],
    )

@pytest.mark.parametrize(
    "attribute",
    [
        "overall",
        "by_fold",
        "by_horizon",
    ],
)
def test_artifact_reader_evaluation_values(
    persisted_artifacts,
    attribute,
):
    # Test the retrieved evaluation metrics

    result = load_test_artifacts(
        persisted_artifacts
    )

    actual = getattr(
        result.evaluation,
        attribute,
    )

    expected = persisted_artifacts[attribute]

    pd.testing.assert_frame_equal(
        actual,
        expected,
        check_exact=True,
    )


def test_artifact_reader_metadata_values(
    persisted_artifacts,
):
    # Test metadata retrieval

    result = load_test_artifacts(
        persisted_artifacts
    )

    assert (
        result.metadata 
        == persisted_artifacts["metadata"]
    )

def test_artifact_reader_directory(
    persisted_artifacts,
):
    # Test the returned artifact directory

    result = load_test_artifacts(
        persisted_artifacts
    )

    assert (
        result.artifact_dir
        == persisted_artifacts["artifact_dir"]
    )

    assert result.artifact_dir.is_dir()

@pytest.mark.parametrize(
    "column",
    [
        "forecast_origin",
        "target_timestamp",
    ],
)
def test_artifact_reader_restores_timestamps(
    persisted_artifacts,
    column,
):
    # test timestamp restoration

    result = load_test_artifacts(
        persisted_artifacts
    )

    assert pd.api.types.is_datetime64_any_dtype(
        result.forecasts[column]
    )


def test_artifact_reader_does_not_modify_files(
    persisted_artifacts,
):
    # Test that reading does not modify stored files

    artifact_dir = persisted_artifacts[
        "artifact_dir"
    ]

    before = {
        path.name: path.read_bytes()
        for path in artifact_dir.iterdir()
        if path.is_file()
    }

    load_test_artifacts(
        persisted_artifacts
    )

    after = {
        path.name: path.read_bytes()
        for path in artifact_dir.iterdir()
        if path.is_file()
    }

    assert before == after

# iterdir() returns the entries within a directory.
# read_bytes() reads the raw binary content of a file.


#***********************************************************
""" Category B: Filesystem and Identifier Validation """
""" Does the reader reject missing files and invalid locations? """
""" In Category A, we tested the **happy path** - 
the behaviour of our reader when everything is correct. """
""" In Category B, we will test the **negative paths** - 
how the reader behaves when the filesystem or supplied identifiers are invalid."""
#***********************************************************

def test_artifact_reader_rejects_missing_root(
    tmp_path,
):
    # Test a nonexistent artifact root

    with pytest.raises(
        FileNotFoundError,
        match="Artifact directory not found",
    ):
        load_experiment_artifacts(
            artifact_root=tmp_path / "nonexistent",
            experiment_name="experiment_01",
            run_id="run_001",
        )

def test_artifact_reader_rejects_missing_experiment(
    persisted_artifacts,
):
    # Test a nonexistent experiment
    # Here the artifcat root exists, but the requested experiment does not.

    with pytest.raises(
        FileNotFoundError,
        match="Artifact directory not found",
    ):
        load_experiment_artifacts(
            artifact_root=persisted_artifacts[
                "artifact_root"
            ],
            experiment_name="unknown_experiment",
            run_id=persisted_artifacts["run_id"],
        )


# Missing Root --> Missing Experiment --> Missing Run
def test_artifact_reader_rejects_missing_run(
    persisted_artifacts,
):
    # test a nonexistent run
    with pytest.raises(
        FileNotFoundError,
        match="Artifact directory not found",
    ):
        load_experiment_artifacts(
            artifact_root=persisted_artifacts[
                "artifact_root"
            ],
            experiment_name=persisted_artifacts[
                "experiment_name"
            ],
            run_id="unknown_run",
        )

@pytest.mark.parametrize(
    "filename",
    [
        "forecasts.csv",
        "metrics_overall.csv",
        "metrics_by_fold.csv",
        "metrics_by_horizon.csv",
        "metadata.json",
    ],
)
def test_artifact_reader_rejects_missing_file(
    persisted_artifacts,
    filename,
):
    # Test missing required artifact files
    file_path = (
        persisted_artifacts["artifact_dir"]
        / filename
    )

    file_path.unlink()

    with pytest.raises(
        FileNotFoundError,
        match="Missing required artifact files",
    ) as exc_info:

        load_test_artifacts(
            persisted_artifacts
        )

    assert filename in str(exc_info.value)

# Path.unlink(). The unlink() method removes a file from teh system.
# Pytgon concept: Capturing an exception
# The variable 'exc_info' contains information about the captured exception.
# We can retrieve the exception message using: str(exc_info.value)


def test_artifact_reader_reports_multiple_missing_files(
    persisted_artifacts,
):
    # test when multipe artifact files are missing 

    artifact_dir = persisted_artifacts[
        "artifact_dir"
    ]

    missing_files = [
        "forecasts.csv",
        "metadata.json",
    ]

    for filename in missing_files:
        (artifact_dir / filename).unlink()

    with pytest.raises(
        FileNotFoundError,
        match="Missing required artifact files."
    ) as exc_info:

        load_test_artifacts(
            persisted_artifacts
        )

    for filename in missing_files:
        assert filename in str(exc_info.value)

# Why is teh above a separate test?
# Our implementation collects all missing files before rainsing an exception. 
# This is more important that reporting only the first missing file.
# This is sometimes called **error aggregation**.


def test_artifact_reader_rejects_directory_as_file(
    persisted_artifacts,
):
    # Test when a required file is actually a directory

    file_path = (
        persisted_artifacts["artifact_dir"]
        / "forecasts.csv"
    )

    file_path.unlink()

    file_path.mkdir()

    with pytest.raises(
        FileNotFoundError,
        match="Missing required artifact files",
    ):
        load_test_artifacts(
            persisted_artifacts
        )

# path.exists(): Whether the path exists
# path.is_file(): Whether the path refers to a file
# path.is_dir(): Whether the apth refers to a directory.

@pytest.mark.parametrize(
    "experiment_name",
    [
        "",
        "..",
        "../outside",
        "experiment 01",
        "experiment/01",
        None,
    ],
)
def test_artifact_reader_rejects_invalid_experiment_name(
    tmp_path,
    experiment_name,
):
    # test invalid experiment identifiers

    with pytest.raises(
        ValueError,
        match="Invalid identifier|Identifier must be a string",
    ):
        load_experiment_artifacts(
            artifact_root=tmp_path,
            experiment_name=experiment_name,
            run_id="run_001",
        )



@pytest.mark.parametrize(
    "run_id",
    [
        "",
        "..",
        "../outside",
        "run 001",
        "run/001",
        None,
    ],
)
def test_artifact_reader_rejects_invalid_run_id(
    tmp_path,
    run_id,
):
    # Test invalid run identifiers

    with pytest.raises(
        ValueError,
        match="Invalid identifier|Identifier must be a string",
    ):
        load_experiment_artifacts(
            artifact_root=tmp_path,
            experiment_name="experiment_01",
            run_id=run_id,
        )


# Path Traversal: Path traversal occurs when an identifier containing directory navigation characters 
# allow a programs to access locations outside its intended directory.
#***********************************************************
""" Category C: Data Integrity """
""" Does the reader detect inconsistent or malformed stored information? """
#***********************************************************
# Category B established that required file exist.
# However, the existence of a file does not guarantee that its content are valid.
# We now need to verify the contents of those files.
# Metadata Validation: JSON format, Object Structure, Experiment identity, Run Identity
# Forecast Validation: Nonempty records, Run identity, Timestamp parsing, CSV reliability
# Metadata + Forecast Validation --> Return ExperimentArtifacts

# Structural Validity vs Semantic Validity
# Validation type | Question | Example |
# Structural | Is the expected structure present? | Does metadata.json exist? |
# Synctactic | Is the representattion correctly formatted? | Is the JSON parseable? |
# Semantic | Does the information make sense in its context? | Does the metadata belong to teh requested run? |

def test_artifact_reader_rejects_malformed_json(
    persisted_artifacts,
):
    # Test malformed JSON metadata
    metadata_path = (
        persisted_artifacts["artifact_dir"]
        / "metadata.json"
    )

    metadata_path.write_text(
        '{"run_id": ',
        encoding="utf-8",
    )

    with pytest.raises(json.JSONDecodeError):

        load_test_artifacts(
            persisted_artifacts
        )

# Python concept: Exception Hierarchy
#JSONDecodeError is a specialised exception that inherits from ValueError
# BaseException --> Exception --> ValueError -- > JSONDecodeError

@pytest.mark.parametrize(
    "invalid_metadata",
    [
        [],
        "invalid_metadata",
        123,
        None,
    ],
)
def test_artifact_reader_rejects_non_object_metadata(
    persisted_artifacts,
    invalid_metadata,
):
    # Test valid JSON with an invalid metadata structure

    metadata_path = (
        persisted_artifacts["artifact_dir"]
        / "metadata.json"
    )

    metadata_path.write_text(
        json.dumps(invalid_metadata),
        encoding="utf-8",
    )

    with pytest.raises(
        ValueError,
        match="Artifact metadata must be a JSON object",
    ):
        load_test_artifacts(
            persisted_artifacts
        )




@pytest.mark.parametrize(
    "field, invalid_value, error_message",
    [
        (
            "run_id",
            "different_run",
            "Metadata run_id does not match",
        ),
        (
            "experiment_name",
            "different_experiment",
            "Metadata experiment name does not match",
        ),
    ],
)
def test_artifact_reader_rejects_inconsistent_metadata(
    persisted_artifacts,
    field,
    invalid_value,
    error_message,
):

    # Test inconsistent metadata identifiers

    metadata = persisted_artifacts[
        "metadata"
    ].copy()

    metadata[field] = invalid_value

    metadata_path = (
        persisted_artifacts["artifact_dir"]
        / "metadata.json"
    )

    metadata_path.write_text(
        json.dumps(metadata),
        encoding="utf-8",
    )

    with pytest.raises(
        ValueError,
        match=error_message,
    ):

        load_test_artifacts(
            persisted_artifacts
        )

# S/W Engg Concept: Referential Integrity
# Our experiment has three representations of its identity
# Directory identity <--> Metadata Identity <--> Forecast Identity
# If these representations disagree, we cannot reliably establish which experiment produced the stored forecasts


@pytest.mark.parametrize(
    "field, error_message",
    [
        (
            "run_id",
            "Metadata run_id does not match",
        ),
        (
            "experiment_name",
            "Metadata experiment name does not match"
        ),
    ],
)
def test_artifact_reader_rejects_msiing_metadata_identifier(
    persisted_artifacts,
    field,
    error_message,
):
    # Test missing metadata identifiers
    metadata = persisted_artifacts[
        "metadata"
    ].copy()

    metadata.pop(field)

    metadata_path = (
        persisted_artifacts["artifact_dir"]
        / "metadata.json"
    ) 

    metadata_path.write_text(
        json.dumps(metadata),
        encoding="utf-8",
    )

    with pytest.raises(
        ValueError,
        match=error_message
    ):

        load_test_artifacts(
            persisted_artifacts
            )


def test_artifact_reader_rejects_empty_forecasts(
    persisted_artifacts,
):
    # Test empty forecasts records

    forecasts = persisted_artifacts[
        "forecasts"
    ].iloc[0:0]

    forecasts.to_csv(
        persisted_artifacts["artifact_dir"]
        / "forecasts.csv",
        index=False,
    )

    with pytest.raises(
        ValueError,
        match="Cannot load empty forecasts",
    ):
        load_test_artifacts(
            persisted_artifacts
        )



def test_artifact_reader_rejects_missing_run_id_column(
    persisted_artifacts,
):
    # Test missing forecast run ID column
    forecasts = persisted_artifacts[
        "forecasts"
    ].drop(columns=["run_id"])

    forecasts.to_csv(
        persisted_artifacts["artifact_dir"]
        / "forecasts.csv",
        index=False
    )

    with pytest.raises(
        ValueError,
        match="Forecasts must contain run_id"
    ):
        load_test_artifacts(
            persisted_artifacts
        )
# ********************************************************************************************
@pytest.mark.parametrize(
    "invalid_run_id",
    [
        "different_id",
        None,
    ],
)
def test_artifact_reader_rejects_inconsistent_forecast_run_id(
    persisted_artifacts,
    invalid_run_id,
):
    # Test inconsistent forecast run IDs
    forecasts = persisted_artifacts[
        "forecasts"
    ].copy(deep=True)

    forecasts.loc[0, "run_id"] = invalid_run_id

    forecasts.to_csv(
        persisted_artifacts["artifact_dir"]
        / "forecasts.csv",
        index=False,
    )

    with pytest.raises(
        ValueError,
        match="Forecast run_id does not match",
    ):
        load_test_artifacts(
            persisted_artifacts
        )

# ********************************************************************************************
@pytest.mark.parametrize(
    "column",
    [
        "forecast_origin",
        "target_timestamp",
    ],
)
def test_artifact_reader_rejects_invalid_timestamp(
    persisted_artifacts,
    column,
):
    # test malformed timestamps

    forecasts = persisted_artifacts[
        "forecasts"
    ].copy(deep=True)

    forecasts[column] = forecasts[column].astype(str)

    forecasts.loc[0, column] = "not-a-date"

    forecasts.to_csv(
        persisted_artifacts["artifact_dir"]
        / "forecasts.csv",
        index=False,
    )

    with pytest.raises(ValueError):

        load_test_artifacts(
            persisted_artifacts
        )

# ********************************************************************************************
@pytest.mark.parametrize(
    "filename",
    [
        "forecasts.csv",
        "metrics_overall.csv",
        "metrics_by_fold.csv",
        "metrics_by_horizon.csv",
    ],
)
def test_artifact_reader_rejects_empty_csv_file(
    persisted_artifacts,
    filename,
):
    # Test Completely empty CSV files
    file_path = (
        persisted_artifacts["artifact_dir"]
        / filename
    )

    file_path.write_text(
        "",
        encoding="utf-8",
    )

    with pytest.raises(pd.errors.EmptyDataError):

        load_test_artifacts(
            persisted_artifacts
        )

#***********************************************************
""" Category D: Round-trip Integration """
""" Can we write an experiment and reconstruct it correctly? """
#***********************************************************

def test_artifact_round_trip_forecasts(
    round_trip_artifacts,
):
    # Test forecast round-trip equivalence

    result = load_test_artifacts(
        round_trip_artifacts
    )

    pd.testing.assert_frame_equal(
        result.forecasts,
        round_trip_artifacts["forecasts"],
        check_exact=True,
    )

# ********************************************************************************************
@pytest.mark.parametrize(
    "attribute",
    [
        "overall",
        "by_fold",
        "by_horizon",
    ],
)
def test_artifact_round_trip_evaluation(
    round_trip_artifacts,
    attribute,
):
    # Test evaluation round-trip equivalence

    result = load_test_artifacts(
        round_trip_artifacts
    )

    actual = getattr(
        result.evaluation,
        attribute,
    )

    expected = getattr(
        round_trip_artifacts["evaluation"],
        attribute,
    )

    pd.testing.assert_frame_equal(
        actual,
        expected,
        check_exact=True,
    )

# ********************************************************************************************

def test_artifact_round_trip_metadata(
    round_trip_artifacts,
):
    # Test metadata round-trip equivalence

    result = load_test_artifacts(
        round_trip_artifacts,
    )

    assert (
        result.metadata
        == round_trip_artifacts["metadata"]
    )

# The above generates two test cases
# We are verifying that the model information, dataset information, backtesting configuration, 
# and experiment identifiers survive serialization and deserialization.
# ********************************************************************************************
def test_artifact_round_trip_directory(
    round_trip_artifacts,
):
    # Test artifact directory consistency

    result = load_test_artifacts(
        round_trip_artifacts
    )

    assert (
        result.artifact_dir
        == round_trip_artifacts["artifact_dir"]
    )
# ********************************************************************************************
def test_artifact_round_trip_re_evaluation(
    round_trip_artifacts,
):
    # Test whether retrieved forecasts can be evaluated again

    result = load_test_artifacts(
        round_trip_artifacts
    )

    recalculated = evaluate_forecasts(
        result.forecasts
    )

    for attribute in (
        "overall",
        "by_fold",
        "by_horizon",
    ):

        actual = getattr(
            recalculated,
            attribute,
        )

        expected = getattr(
            result.evaluation,
            attribute,
        )

        pd.testing.assert_frame_equal(
            actual,
            expected,
            check_exact=True,
        )
# ********************************************************************************************
def test_artifact_round_trip_expected_mae(
    round_trip_artifacts,
):
    #Test independent numerical expectations

    result = load_test_artifacts(
        round_trip_artifacts
    )

    expected_mae = {
        "seasonal_naive": 2.0,
        "mean": 8.0,
    }

    model_id = round_trip_artifacts[
        "model_id"
    ]

    actual_mae = (
        result.evaluation.overall
        .iloc[0]["mae"]
    )
    
    assert actual_mae == pytest.approx(
        expected_mae[model_id]
    )
# ********************************************************************************************











# ********************************************************************************************
""" Gyan
# tmp_path is a built-in pytest fixture taht provides a unique temporaray directory for each test.
# tmp_path returns a pathlib.Path object.
# Temporaray directory: A filesystem location intended for temporary operations
# Test Fixture: Reusable setup that supplies dependencies to tests
# test Isolation: Preventing one test from interfering with another
# Test Data: Controlled information used to verify behavior
# Filesystem Testing: Testing software taht reads, writes or manipulates files
# test Oracle: Independently established expected results against which actual results are checked."""
# ********************************************************************************************
