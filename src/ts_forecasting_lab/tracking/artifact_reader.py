"""Retrieve persisted forecasting experiment artifacts."""

# Imports
import json 

from dataclasses import dataclass
from pathlib import Path 

import pandas as pd

from ts_forecasting_lab.evaluation.runner import (
    EvaluationResults,
)

from ts_forecasting_lab.tracking.artifact_writer import (
    validate_identifier,
)

# Defined required artifact files
# This tuple represents our current artifcat storage contract.
REQUIRED_ARTIFACT_FILES = (
    "forecasts.csv",
    "metrics_overall.csv",
    "metrics_by_fold.csv",
    "metrics_by_horizon.csv",
    "metadata.json",
)



# Define the return dataclass
@dataclass
class ExperimentArtifacts:
    """Artifacts retrieved from a persisted experiment run."""

    forecasts: pd.DataFrame
    evaluation: EvaluationResults
    metadata: dict
    artifact_dir: Path 


# Define the reader function.
def load_experiment_artifacts(
        *,
        artifact_root: Path,
        experiment_name: str,
        run_id: str,
) -> ExperimentArtifacts:
    """Retrieve and validated persistent experiment artifacts."""

    validate_identifier(experiment_name)
    validate_identifier(run_id)

    artifact_dir = (
        Path(artifact_root)
        / "experiments"
        / experiment_name
        / run_id
    )

    if not artifact_dir.is_dir():
        raise FileNotFoundError(
            f"Artifact directory not found: {artifact_dir}"
        )

    missing_files = [
        filename
        for filename in REQUIRED_ARTIFACT_FILES
        if not (artifact_dir / filename).is_file()
    ]

    if missing_files:
        raise FileNotFoundError(
            f"Missing required artifact files: {missing_files}"
        )

    metadata = json.loads(
        (artifact_dir / "metadata.json").read_text(
            encoding="utf-8"
        )
    )

    if not isinstance(metadata, dict):
        raise ValueError(
            "Artifact metadata must be a JSON object."
        )

    if metadata.get("run_id") != run_id:
        raise ValueError(
            "Metadata run_id does not match supplied run_id."
        )

    if metadata.get("experiment_name") != experiment_name:
        raise ValueError(
            "Metadata experiment name does not match."
        )

    forecasts = pd.read_csv(
        artifact_dir / "forecasts.csv",
        dtype={
            "run_id": str,
            "model_id": str,
            "series_id": str,
        },
        float_precision="round_trip",
    )

    if forecasts.empty:
        raise ValueError(
            "Cannot load empty forecasts."
        )

    if "run_id" not in forecasts.columns:
        raise ValueError(
            "Forecasts must contain run_id."
        )

    if (
        forecasts["run_id"].isna().any()
        or not forecasts["run_id"].eq(run_id).all()
    ):
        raise ValueError(
            "Forecasts run_id does not match supplied run_id."
        )

    for column in (
        "forecast_origin",
        "target_timestamp",
    ):
        if column in forecasts.columns:
            forecasts[column] = pd.to_datetime(
                forecasts[column],
                errors="raise",
            )

    evaluation = EvaluationResults(
        overall=pd.read_csv(
            artifact_dir / "metrics_overall.csv",
            float_precision="round_trip",
        ),
        by_fold=pd.read_csv(
            artifact_dir / "metrics_by_fold.csv",
            float_precision="round_trip"
        ),
        by_horizon=pd.read_csv(
            artifact_dir / "metrics_by_horizon.csv",
            float_precision="round_trip"
        ),
    )

    return ExperimentArtifacts(
        forecasts=forecasts,
        evaluation=evaluation,
        metadata=metadata,
        artifact_dir=artifact_dir,
    )
    
