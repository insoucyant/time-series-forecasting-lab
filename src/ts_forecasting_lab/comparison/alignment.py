"""Observation-level alignment of orecasting model outputs."""

import pandas as pd

from ts_forecasting_lab.comparison.validation import (
    MATCHING_COLUMNS,
    validate_comparison_inputs,
)

def align_forecasts(
        forecasts: pd.DataFrame,
) -> pd.DataFrame:
    """Align comparable model forecasts by observation."""

    validate_comparison_inputs(forecasts)

    actuals = (
        forecasts[
            [*MATCHING_COLUMNS, "y_true"]
        ]
        .drop_duplicates(
            subset=MATCHING_COLUMNS
        )
        .set_index(MATCHING_COLUMNS)["y_true"]
        .sort_index()
    )

    predictions = forecasts.pivot(
        index=MATCHING_COLUMNS,
        columns="model_id",
        values="y_pred",
    ).sort_index()

    predictions = predictions.add_prefix(
        "y_pred__"
    )

    aligned = pd.concat(
        [actuals, predictions],
        axis=1
    )

    aligned.columns.name = None

    return aligned.reset_index()