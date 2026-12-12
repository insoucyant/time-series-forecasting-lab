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



