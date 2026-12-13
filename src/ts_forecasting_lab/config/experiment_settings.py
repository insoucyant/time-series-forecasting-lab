"""Public interface for loading experiment configurations."""

from pathlib import Path

from ts_forecasting_lab.config.reader import (
    load_yaml_config,
)

from ts_forecasting_lab.config.experiment_schema import (
    ExperimentConfig,
)

def load_experiment_config(
        config_path: str | Path,
) -> ExperimentConfig:
    """Load and validate an experiment configuration."""

    path = Path(config_path) # Input Normalization

    raw_config = load_yaml_config(path)

    config = ExperimentConfig.model_validate(
        raw_config
    )

    return config 

