"""Small deterministic summaries for the synthetic public demo."""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import mannwhitneyu

from analytics.synthetic_data import FEATURES, TARGET


NOTICE = "Illustrative output computed from generated fictional data; not real player evidence."


def _validate(cohort: pd.DataFrame) -> None:
    required = set(FEATURES) | {TARGET}
    missing = required.difference(cohort.columns)
    if missing:
        raise ValueError("cohort is missing required synthetic-demo columns")
    if cohort.empty or cohort[TARGET].isna().any():
        raise ValueError("cohort must be non-empty with a complete example outcome")


def _wilson(successes: int, total: int, z: float = 1.959963984540054) -> tuple[float, float]:
    if total == 0:
        return (0.0, 0.0)
    p = successes / total
    denom = 1 + z * z / total
    center = (p + z * z / (2 * total)) / denom
    radius = z * np.sqrt((p * (1 - p) + z * z / (4 * total)) / total) / denom
    return (max(0.0, center - radius), min(1.0, center + radius))


def retention_summary(cohort: pd.DataFrame) -> dict:
    """Summarize the fictional binary outcome with a Wilson interval."""
    _validate(cohort)
    size = int(len(cohort))
    count = int(cohort[TARGET].sum())
    return {
        "demo": True,
        "notice": NOTICE,
        "cohort_size": size,
        "retained_count": count,
        "not_retained_count": size - count,
        "retention_rate": count / size,
        "wilson_95": _wilson(count, size),
    }


def _activity_band(cohort: pd.DataFrame) -> pd.Series:
    total = cohort.loc[:, FEATURES[:3]].sum(axis=1)
    return pd.cut(total, bins=[-1, 25, 55, np.inf], labels=["light", "regular", "high"])


def compare_segments(cohort: pd.DataFrame) -> dict:
    """Compare fixed synthetic activity bands using the same transparent rules."""
    _validate(cohort)
    work = cohort.assign(_segment=_activity_band(cohort))
    rows = []
    for label in ("light", "regular", "high"):
        group = work[work["_segment"] == label]
        size = int(len(group))
        successes = int(group[TARGET].sum())
        rows.append(
            {
                "segment": label,
                "count": size,
                "share": size / len(work),
                "retention_rate": successes / size if size else 0.0,
                "wilson_95": _wilson(successes, size),
            }
        )
    return {"demo": True, "notice": NOTICE, "segments": rows}


def engagement_trajectory(cohort: pd.DataFrame) -> dict:
    """Compare daily synthetic activity minutes by generated outcome."""
    _validate(cohort)
    days = []
    for day, feature in enumerate(FEATURES[:3], start=1):
        returned = cohort.loc[cohort[TARGET] == 1, feature]
        not_returned = cohort.loc[cohort[TARGET] == 0, feature]
        days.append(
            {
                "day": f"Day {day}",
                "returned_median_minutes": float(returned.median()),
                "not_returned_median_minutes": float(not_returned.median()),
            }
        )
    return {"demo": True, "notice": NOTICE, "days": days}


def analyze_feature_associations(cohort: pd.DataFrame) -> dict:
    """Report exploratory rank associations, with no causal interpretation."""
    _validate(cohort)
    yes = cohort[TARGET] == 1
    results = []
    for feature in FEATURES:
        a = cohort.loc[yes, feature].to_numpy()
        b = cohort.loc[~yes, feature].to_numpy()
        if len(a) and len(b):
            u = float(mannwhitneyu(a, b, alternative="two-sided").statistic)
            delta = 2 * u / (len(a) * len(b)) - 1
            p_value = float(mannwhitneyu(a, b, alternative="two-sided").pvalue)
        else:
            delta, p_value = 0.0, 1.0
        results.append(
            {
                "feature": feature,
                "returned_median": float(np.median(a)) if len(a) else 0.0,
                "not_returned_median": float(np.median(b)) if len(b) else 0.0,
                "rank_effect_delta": float(delta),
                "p_value_exploratory": p_value,
            }
        )
    return {"demo": True, "notice": NOTICE, "associations": results}


def build_behavior_segments(cohort: pd.DataFrame) -> dict:
    """Discover readable rule-based groups from fictional activity patterns."""
    _validate(cohort)
    challenge = cohort["puzzle_rounds_early"]
    social = cohort["social_actions_early"]
    total = cohort.loc[:, FEATURES[:3]].sum(axis=1)
    labels = np.select(
        [challenge >= challenge.quantile(0.75), social >= social.quantile(0.75), total <= total.quantile(0.25)],
        ["puzzle focused", "socially active", "low activity"],
        default="mixed activity",
    )
    work = cohort.assign(_segment=labels)
    rows = []
    for label in ("puzzle focused", "socially active", "low activity", "mixed activity"):
        group = work[work["_segment"] == label]
        count = len(group)
        rows.append(
            {
                "segment": label,
                "count": int(count),
                "share": float(count / len(work)),
                "retention_rate": float(group[TARGET].mean()) if count else 0.0,
            }
        )
    definitions = [
        "Puzzle focused: puzzle rounds at or above the synthetic cohort's 75th percentile.",
        "Socially active: remaining rows with social actions at or above the 75th percentile.",
        "Low activity: remaining rows with total example minutes at or below the 25th percentile.",
        "Mixed activity: all remaining synthetic rows.",
    ]
    return {"demo": True, "notice": NOTICE, "segments": rows, "definitions": definitions}


def make_experiment_ideas(cohort: pd.DataFrame) -> dict:
    """Produce generic fictional experiment prompts, never treatment claims."""
    _validate(cohort)
    summary = retention_summary(cohort)
    ideas = [
        {
            "title": "Test a shorter first-session tutorial",
            "prompt": "In a fictional controlled test, compare a shorter tutorial with the current tutorial and predefine a return-rate outcome.",
            "demo_cohort_size": summary["cohort_size"],
        },
        {
            "title": "Test an optional social introduction",
            "prompt": "Randomize an optional social introduction and check both the primary outcome and guardrail metrics.",
            "demo_cohort_size": summary["cohort_size"],
        },
    ]
    return {"demo": True, "notice": NOTICE, "ideas": ideas}


def answer_demo_question(question: str, cohort: pd.DataFrame) -> str:
    """Map a short natural-language prompt to a deterministic demo function."""
    text = question.casefold()
    if any(word in text for word in ("discover", "define")):
        result = build_behavior_segments(cohort)
        return f"Rule-based synthetic segment definitions: {result['definitions']}"
    if any(word in text for word in ("segment", "group", "compare")):
        result = compare_segments(cohort)
        return f"Illustrative segment comparison (synthetic only): {result['segments']}"
    if any(word in text for word in ("engagement", "trajectory", "daily", "day")):
        result = engagement_trajectory(cohort)
        return f"Illustrative engagement trajectory (synthetic only): {result['days']}"
    if any(word in text for word in ("feature", "association", "correlat")):
        result = analyze_feature_associations(cohort)
        return f"Exploratory synthetic feature associations (not causal): {result['associations']}"
    if any(word in text for word in ("hypoth", "experiment", "idea", "test")):
        result = make_experiment_ideas(cohort)
        return f"Fictional experiment prompts (not treatment-effect estimates): {result['ideas']}"
    result = retention_summary(cohort)
    return (
        "Illustrative synthetic cohort only. "
        f"Retention was {result['retention_rate']:.1%} "
        f"({result['retained_count']:,}/{result['cohort_size']:,}; "
        f"95% Wilson interval {result['wilson_95'][0]:.1%}–{result['wilson_95'][1]:.1%})."
    )
