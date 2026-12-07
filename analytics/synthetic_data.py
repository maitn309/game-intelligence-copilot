"""Generate a reproducible fictional cohort; no identifier or file is created."""

from __future__ import annotations

import numpy as np
import pandas as pd


DEFAULT_SEED = 20261207
FEATURES = (
    "play_minutes_day_1",
    "play_minutes_day_2",
    "play_minutes_day_3",
    "puzzle_rounds_early",
    "social_actions_early",
    "collection_actions_early",
)
TARGET = "returned_in_example_window"


def make_synthetic_cohort(n: int = 1500, seed: int = DEFAULT_SEED) -> pd.DataFrame:
    """Return fictional activity counts with a reproducible generated outcome.

    There are deliberately no names, account keys, dates, device fields, or raw
    event records in this demonstration table.
    """
    if n < 20:
        raise ValueError("n must be at least 20 to form a useful illustrative cohort")
    rng = np.random.default_rng(seed)
    latent = rng.normal(0.0, 1.0, n)
    minute_rate = np.exp(2.0 + 0.30 * latent)[:, None]
    minutes = np.clip(rng.poisson(minute_rate, size=(n, 3)), 0, 180)
    puzzles = rng.poisson(np.exp(1.0 + 0.38 * latent))
    social = rng.poisson(np.exp(0.1 + 0.22 * latent))
    collection = rng.poisson(np.exp(0.5 + 0.30 * latent))
    engagement = minutes.sum(axis=1)
    logits = -1.65 + 0.024 * engagement + 0.12 * puzzles + 0.13 * social + 0.08 * collection
    probability = 1.0 / (1.0 + np.exp(-np.clip(logits, -12, 12)))
    returned = rng.binomial(1, probability)
    return pd.DataFrame(
        {
            "play_minutes_day_1": minutes[:, 0],
            "play_minutes_day_2": minutes[:, 1],
            "play_minutes_day_3": minutes[:, 2],
            "puzzle_rounds_early": puzzles,
            "social_actions_early": social,
            "collection_actions_early": collection,
            TARGET: returned.astype(int),
        }
    )
