"""Tests for strict forecasting model comparison validation."""

import numpy as np
import pandas as pd
import pytest 

from ts_forecasting_lab.comparison.validation import (
    validate_comparison_inputs,
)

