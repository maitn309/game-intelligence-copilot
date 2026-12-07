import pandas as pd
import pytest

from analytics.synthetic_data import DEFAULT_SEED, FEATURES, TARGET, make_synthetic_cohort
from analytics.tools import (
    answer_demo_question,
    analyze_feature_associations,
    build_behavior_segments,
    compare_segments,
    engagement_trajectory,
    make_experiment_ideas,
    retention_summary,
)


@pytest.fixture(scope="module")
def cohort():
    return make_synthetic_cohort()


def test_synthetic_generation_is_reproducible_and_identifier_free():
    left = make_synthetic_cohort(100, DEFAULT_SEED)
    right = make_synthetic_cohort(100, DEFAULT_SEED)
    pd.testing.assert_frame_equal(left, right)
    assert set(left.columns) == set(FEATURES) | {TARGET}
    assert left[TARGET].isin([0, 1]).all()
    assert (left.loc[:, FEATURES] >= 0).all().all()


def test_generator_rejects_too_small_cohorts():
    with pytest.raises(ValueError):
        make_synthetic_cohort(1)


def test_retention_summary_returns_consistent_counts_and_interval(cohort):
    result = retention_summary(cohort)
    assert result["demo"] is True
    assert result["cohort_size"] == len(cohort)
    assert result["retained_count"] + result["not_retained_count"] == len(cohort)
    assert result["wilson_95"][0] <= result["retention_rate"] <= result["wilson_95"][1]


def test_segment_comparison_covers_cohort(cohort):
    result = compare_segments(cohort)
    assert sum(row["count"] for row in result["segments"]) == len(cohort)
    assert sum(row["share"] for row in result["segments"]) == pytest.approx(1.0)
    assert all(0 <= row["retention_rate"] <= 1 for row in result["segments"])


def test_engagement_trajectory_has_three_days_and_two_groups(cohort):
    result = engagement_trajectory(cohort)
    assert [row["day"] for row in result["days"]] == ["Day 1", "Day 2", "Day 3"]
    assert all(row["returned_median_minutes"] >= 0 for row in result["days"])
    assert all(row["not_returned_median_minutes"] >= 0 for row in result["days"])


def test_feature_associations_cover_generated_features(cohort):
    result = analyze_feature_associations(cohort)
    assert {row["feature"] for row in result["associations"]} == set(FEATURES)
    assert all(-1 <= row["rank_effect_delta"] <= 1 for row in result["associations"])
    assert all(0 <= row["p_value_exploratory"] <= 1 for row in result["associations"])


def test_discovered_segments_partition_the_cohort(cohort):
    result = build_behavior_segments(cohort)
    assert sum(row["count"] for row in result["segments"]) == len(cohort)
    assert len(result["definitions"]) == len(result["segments"])


def test_experiment_ideas_are_explicitly_fictional(cohort):
    result = make_experiment_ideas(cohort)
    assert result["demo"] is True
    assert len(result["ideas"]) >= 1
    assert all("fictional" in idea["prompt"].lower() or "randomize" in idea["prompt"].lower() for idea in result["ideas"])


@pytest.mark.parametrize(
    ("question", "expected"),
    [
        ("retention rate", "retention was"),
        ("compare segments", "segment comparison"),
        ("engagement trajectory", "trajectory"),
        ("feature association", "associations"),
        ("discover segments", "definitions"),
        ("experiment hypothesis", "experiment prompts"),
    ],
)
def test_offline_question_router_reaches_each_tool(cohort, question, expected):
    assert expected in answer_demo_question(question, cohort).lower()


def test_tool_rejects_unexpected_schema():
    with pytest.raises(ValueError, match="required synthetic-demo columns"):
        retention_summary(pd.DataFrame({"value": [1]}))
