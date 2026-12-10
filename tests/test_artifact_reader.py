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
                ["2026-01-01"] * 3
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
        artifact_dir / "mtrics_overall.csv",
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
        "meatdata": metadata,
    }

#***********************************************************
""" Category A: Successful Retrieval """
""" Does the reader return the expected objects and data? """
#***********************************************************



#***********************************************************
""" Category B: Filesystem and identifier validation """
""" Does the reader reject missing files and invalid locations? """
#***********************************************************



#***********************************************************
""" Category C: Data Integrity """
""" Does the reader detect inconsistent or malformed stored information? """
#***********************************************************


#***********************************************************
""" Category D: Round-trip Integration """
""" Can we write an experiment and reconstruct it correctly? """
#***********************************************************