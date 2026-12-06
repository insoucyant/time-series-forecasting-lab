import numpy as np
import pandas as pd

from ts_forecasting_lab.evaluation.validation import (
    validate_forecast_structure,
)

MATCHING_COLUMNS = [
    "series_id",
    "fold_id",
    "forecast_origin",
    "target_timestamp",
    "horizon",
]

REQUIRED_COLUMNS = [
    "run_id",
    "model_id",
    *MATCHING_COLUMNS,
    "y_true",
    "y_pred",
    "fit_status",
    "predict_status",
]

def validate_comparison_inputs(
        forecasts: pd.DataFrame,
) -> None:
    """Validate forecast records for strict model comparison."""

    if not isinstance(forecasts, pd.DataFrame):
        raise TypeError(
            "Forecasts must be pandas DataFrame."
        )

    if forecasts.empty:
        raise ValueError(
            "Cannot compare empty forecasts."
        )

    missing = set(REQUIRED_COLUMNS) - set(forecasts.columns)

    if missing:
        raise ValueError(
            f"Missing required columns: {sorted(missing)}"
        )

    if forecasts["model_id"].isna().any():
        raise ValueError(
            "Missing values in model_id."
        )

    if forecasts["model_id"].nunique() < 2:
        raise ValueError(
            "Comparison requires at least two distinct models."
        )


    reference_model_id: str | None = None
    reference_index: pd.MultiIndex | None = None
    reference_actuals: pd.Series | None = None


    for model_id, group in forecasts.groupby(
        "model_id",
        sort=False, 
    ):

        validate_forecast_structure(group)

        for column in ["fit_status", "predict_status"]:

            if not group[column].eq("success").fillna(False).all():
                raise ValueError(
                    f"Model {model_id}: unsuccessful {column}."
                )

        for column in ["y_true", "y_pred"]:

            values = group[column]

            if (
                not pd.api.types.is_numeric_dtype(values)
                or pd.api.types.is_bool_dtype(values)
                or pd.api.types.is_complex_dtype(values)
            ):
                raise ValueError(
                    f"Model {model_id}: "
                    f"{column} must be real numeric values."
                )

            if values.isna().any():
                raise ValueError(
                    f"Model {model_id}: "
                    f"missing values in {column}."
                )

            if not np.isfinite(
                values.to_numpy(dtype=float)
            ).all():
                raise ValueError(
                    f"Model {model_id}: "
                    f"{column} must contain finite values."
                )

        actuals = (
            group
            .set_index(MATCHING_COLUMNS)["y_true"]
            .sort_index()
        )

        current_index = actuals.index 


        if reference_index is None:

            reference_model_id = model_id
            reference_index = current_index
            reference_actuals = actuals

            continue 

        if not current_index.equals(reference_index):

            missing = reference_index.difference(
                current_index
            )

            extra = current_index.difference(
                reference_index
            )

            raise ValueError(
                f"Model {model_id} has different forecast "
                f"Observations from model {reference_model_id}. "
                f"Missing observations: {len(missing)}. "
                f"Extra observations: {len(extra)}."
            )

        assert reference_actuals is not None

        if not actuals.eq(reference_actuals).all():

            raise ValueError(
                f"Model {model_id} has inconsistent actual "
                f"values compared with model "
                f"{reference_model_id}."
            )

            
