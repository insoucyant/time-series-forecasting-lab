"""Typed configuration schemas for forecasting experiments."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)

from ts_forecasting_lab.backtesting.splitter import (
    BacktestConfig,
)

class StrictConfigModel(BaseModel):
    """Common validation policy for experiment schemas."""

    model_config = ConfigDict(
        extra="forbid",
        strict=True,
    )

class ExperimentSpec(StrictConfigModel):
    """Human-readabale experiment specification."""

    name: str = Field(
        min_length=1,
        pattern=r"^[A-Za-z0-9_-]+$",
    )

    description: str = ""

class DatasetSpec(StrictConfigModel):
    """Dataset identity, structure and source parameters."""

    id: str = Field(
        min_length=1,
        pattern=r"^[A-Za-z0-9_-]+$",
    )

    source: Literal["synthetic", "csv"]

    frequency: str = Field(min_length=1)

    timestamp_col: str = Field(min_length=1)

    target_col: str = Field(min_length=1)

    series_id_col: str | None = None

    parameters: dict[str, Any] = Field(
        default_factory=dict,
    )

    @model_validator(mode="after")
    def validate_column_names(self) -> DatasetSpec:

        columns = [
            self.timestamp_col,
            self.target_col,
        ]

        if self.series_id_col is not None:
            columns.append(self.series_id_col)

        if any(not column.strip() for column in columns):
            raise ValueError(
                "Dataset column names must not be blank."
            )

        if len(columns) != len(set(columns)):
            raise ValueError(
                "Dataset column names must be distinct."
            )

        return self

class ModelSpec(StrictConfigModel):
    """Forecasting model identity and hyperparameters."""

    id: str = Field(
        min_length=1,
        pattern=r"^[A-Za-z0-9_-]+$",
    )

    parameters: dict[str, Any] = Field(
        default_factory=dict,
    )

  
class BacktestingSpec(StrictConfigModel):
    """Declarative specification of the backtetsing protocol."""
    strategy: Literal["expanding", "sliding"]
    initial_train_size: int = Field(gt=0)
    horizon: int = Field(gt=0)
    step: int = Field(default=1, gt=0)
    gap: int = Field(default=0, ge=0)
    window_size: int | None = Field(default=None, gt=0)

    def to_backtest_config(self) -> BacktestConfig:

        return BacktestConfig(**self.model_dump())

    @model_validator(mode="after")
    def validate_backtesting_contract(
        self,
    ) -> BacktestingSpec:

        self.to_backtest_config()

        return self
# self.to_backtest_config --> Retrieves a bound method object
# self.to_backtest_config() --> Executes the method


class EvaluationSpec(StrictConfigModel):
    """Evaluation metrics and model ranking policy."""

    metrics: list[
        Literal["mae", "mse", "rmse", "bias"]
    ] = Field(min_length=1)

    ranking_metric: Literal[
        "mae", "mse", "rmse"
    ] = "mae"

    @field_validator("metrics")
    @classmethod
    def validate_unique_metrics(
        cls,
        metrics: list[str],
    ) -> list[str]:

        if len(metrics) != len(set(metrics)):
            raise ValueError(
                "Evaluation metrics must be unique."
            )

        return metrics

    @model_validator(mode="after")
    def validate_ranking_metric(self) -> EvaluationSpec:

        if self.ranking_metric not in self.metrics:
            raise ValueError(
                "Ranking metric must be included "
                "in evaluation metrics."
            )

        return self


class ReproducibilitySpec(StrictConfigModel):
    """Configuration for experiment reproducibility."""

    random_seed: int = Field(
        default=42,
        ge=0,
    )

class TrackingSpec(StrictConfigModel):
    """Experiment artifact persistence configuration."""

    artifact_root: str = Field(
        default="artifacts",
        min_length=1,
    )

    enabled: bool = True

    @field_validator("artifact_root")
    @classmethod
    def validate_artifact_root(
        cls,
        value: str,
    ) -> str:

        if not value.strip():
            raise ValueError(
                "Artifact root must not be blank."
            )

        return value

class ExperimentConfig(StrictConfigModel):
    """Root configuration for a forecasting experiment."""

    schema_version: Literal["1.0"]

    experiment: ExperimentSpec

    dataset: DatasetSpec

    models: list[ModelSpec] = Field(
        min_length=2,
    )

    backtesting: BacktestingSpec

    evaluation: EvaluationSpec

    reproducibility: ReproducibilitySpec

    tracking: TrackingSpec

    @field_validator("models")
    @classmethod
    def validate_unique_models(
        cls,
        models: list[ModelSpec],
    ) -> list[ModelSpec]:

        model_ids = [
            model.id for model in models
        ]

        if len(model_ids) != len(set(model_ids)):
            raise ValueError(
                "Model identifiers must be unique."
            )

        return models


