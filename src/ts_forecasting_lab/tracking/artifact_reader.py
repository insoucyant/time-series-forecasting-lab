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
