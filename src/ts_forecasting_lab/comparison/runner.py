"""Orchestrate comparison across forecasting models."""

from dataclasses import dataclass

import pandas as pd

from ts_forecasting_lab.comparison.alignment import (
    align_forecasts,
)

from ts_forecasting_lab.evaluation.runner import (
    evaluate_forecasts,
)

RANKING_METRICS = (
    "mae",
    "mse",
    "rmse",
)


@dataclass
class ComparisonResults:
    """Results os a multi-model forecast comparison"""

    aligned_forecasts: pd.DataFrame
    overall: pd.DataFrame
    by_fold: pd.DataFrame
    by_horizon: pd.DataFrame
    leaderboard: pd.DataFrame

def compare_forecasts(
        forecasts: pd.DataFrame,
        *,
        ranking_metric: str = "mae",
) -> ComparisonResults:
    """Compare models on identical forecast observations."""

    if ranking_metric not in RANKING_METRICS:
        raise ValueError(
            f"Unsupported ranking metric: {ranking_metric}."
            f"Expected one of {RANKING_METRICS}."
        )

    aligned = align_forecasts(forecasts)

    overall_frames = []
    fold_frames = []
    horizon_frames = []

    for model_id, group in forecasts.groupby(
        "model_id",
        sort=True,
    ):

        evaluation = evaluate_forecasts(group)

        overall_frames.append(
            evaluation.overall.assign(
                model_id=model_id
            )
        )

        fold_frames.append(
            evaluation.by_fold.assign(
                model_id=model_id
            )
        )

        horizon_frames.append(
            evaluation.by_horizon.assign(
                model_id=model_id
            )
        )

    overall = pd.concat(
        overall_frames,
        ignore_index=True
    )

    by_fold = pd.concat(
        fold_frames,
        ignore_index=True
    )

    by_horizon = pd.concat(
        horizon_frames,
        ignore_index=True
    )

    leaderboard = overall.sort_values(
        by=[ranking_metric, "model_id"],
        ascending = [True, True],
    ).reset_index(drop=True)

    leaderboard.insert(
        0,
        "rank",
        leaderboard[ranking_metric]
        .rank(method="min", ascending=True)
        .astype(int),
    )


    return ComparisonResults(
        aligned_forecasts=aligned,
        overall=overall,
        by_fold=by_fold,
        by_horizon=by_horizon,
        leaderboard=leaderboard,
    )