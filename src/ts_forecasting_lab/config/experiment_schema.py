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

class DatasetSpec(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        strict=True,
    )

class ModelSpec(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        strict=True,
    )