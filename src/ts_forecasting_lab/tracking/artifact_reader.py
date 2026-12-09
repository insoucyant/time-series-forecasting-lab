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

