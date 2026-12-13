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