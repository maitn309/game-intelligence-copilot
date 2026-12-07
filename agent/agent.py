"""Optional Google ADK wrapper for the independent synthetic demo only."""

from __future__ import annotations

import json

from analytics.synthetic_data import make_synthetic_cohort
from analytics.tools import (
    analyze_feature_associations,
    build_behavior_segments,
    compare_segments,
    engagement_trajectory,
    make_experiment_ideas,
    retention_summary,
)


def _encoded(function) -> str:
    return json.dumps(function(make_synthetic_cohort()), ensure_ascii=True)


def demo_retention_summary() -> str:
    """Return illustrative retention metrics from regenerated fictional rows."""
    return _encoded(retention_summary)


def demo_segment_comparison() -> str:
    """Compare activity bands in the fictional cohort."""
    return _encoded(compare_segments)


def demo_engagement_trajectory() -> str:
    """Summarize day-by-day synthetic activity by the generated outcome."""
    return _encoded(engagement_trajectory)


def demo_feature_associations() -> str:
    """Return exploratory, non-causal synthetic feature comparisons."""
    return _encoded(analyze_feature_associations)


def demo_segment_discovery() -> str:
    """Return rule-based definitions for fictional behavior groups."""
    return _encoded(build_behavior_segments)


def demo_experiment_ideas() -> str:
    """Return generic fictional experiment prompts, not effect estimates."""
    return _encoded(make_experiment_ideas)


def build_root_agent():
    """Build the optional ADK agent only after the user installs its extra."""
    import os

    from google.adk.agents import Agent

    if not (os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")):
        raise RuntimeError("Set your own Gemini API key in the process environment to use the optional agent.")
    if os.environ.get("GEMINI_API_KEY") and not os.environ.get("GOOGLE_API_KEY"):
        os.environ["GOOGLE_API_KEY"] = os.environ["GEMINI_API_KEY"]
    return Agent(
        name="synthetic_player_behavior_demo",
        model=os.environ.get("GEMINI_MODEL", "gemini-2.5-flash"),
        description="Explains deterministic summaries of a fictional generated dataset.",
        instruction=(
            "Use the supplied demo tools for every number. The dataset is entirely synthetic. "
            "Never claim it describes real players, never infer causation, and state limitations. "
            "Do not request identifiers, access files, or generate SQL."
        ),
        tools=[
            demo_retention_summary,
            demo_segment_comparison,
            demo_engagement_trajectory,
            demo_feature_associations,
            demo_segment_discovery,
            demo_experiment_ideas,
        ],
    )
