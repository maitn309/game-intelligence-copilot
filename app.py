"""Streamlit dashboard backed only by deterministic, generated demo data."""

from __future__ import annotations

import os
import asyncio

import pandas as pd
import streamlit as st

from analytics.synthetic_data import make_synthetic_cohort
from analytics.tools import (
    answer_demo_question,
    analyze_feature_associations,
    build_behavior_segments,
    compare_segments,
    engagement_trajectory,
    make_experiment_ideas,
    retention_summary,
)


st.set_page_config(page_title="Player Behavior Intelligence · Demo", page_icon="🎮", layout="wide")


@st.cache_data(show_spinner=False)
def get_cohort() -> pd.DataFrame:
    return make_synthetic_cohort()


def render_dashboard(cohort: pd.DataFrame) -> None:
    st.header("Game health")
    summary = retention_summary(cohort)
    st.caption("DEMO MODE · All records and metrics on this page are reproducible synthetic examples.")
    a, b, c = st.columns(3)
    a.metric("Illustrative retention", f"{summary['retention_rate']:.1%}")
    b.metric("95% Wilson interval", f"{summary['wilson_95'][0]:.1%}–{summary['wilson_95'][1]:.1%}")
    c.metric("Synthetic cohort size", f"{summary['cohort_size']:,}")
    d, e = st.columns(2)
    d.metric("Returned in example", f"{summary['retained_count']:,}")
    e.metric("Did not return in example", f"{summary['not_retained_count']:,}")
    comparison = compare_segments(cohort)
    rows = comparison["segments"]
    st.subheader("Synthetic activity bands")
    st.bar_chart(pd.DataFrame(rows).set_index("segment")[["share"]])
    st.subheader("Illustrative retention by activity band")
    st.bar_chart(pd.DataFrame(rows).set_index("segment")[["retention_rate"]])
    st.caption("Descriptive demo output only. It does not describe real players or a real game.")


def render_behavior(cohort: pd.DataFrame) -> None:
    st.header("Behavior intelligence")
    st.caption("DEMO MODE · Patterns below are generated from fictional records.")
    trajectory = engagement_trajectory(cohort)
    trend = pd.DataFrame(trajectory["days"]).set_index("day")
    st.subheader("Example activity trajectory")
    st.line_chart(trend[["returned_median_minutes", "not_returned_median_minutes"]])
    associations = analyze_feature_associations(cohort)
    st.subheader("Exploratory feature comparisons")
    st.dataframe(pd.DataFrame(associations["associations"]), hide_index=True, use_container_width=True)
    st.caption("Associations in a generated dataset are not causal evidence.")
    segments = build_behavior_segments(cohort)
    st.subheader("Rule-based synthetic segments")
    st.dataframe(pd.DataFrame(segments["segments"]), hide_index=True, use_container_width=True)
    for idea in make_experiment_ideas(cohort)["ideas"]:
        with st.expander(idea["title"]):
            st.write(idea["prompt"])
            st.caption("Fictional brainstorming prompt; a controlled experiment would be needed to estimate impact.")


def render_analyst(cohort: pd.DataFrame) -> None:
    st.header("Analytics demo")
    configured = bool(os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY"))
    if not configured:
        st.info("Offline mode is ready. No API key, network call, or warehouse connection is needed.")
    else:
        st.info("Optional Gemini mode is enabled with your environment key. The offline demo works without it.")
    st.caption("Ask about retention, segments, engagement, feature associations, or experiment ideas.")
    if "demo_messages" not in st.session_state:
        st.session_state.demo_messages = []
    for message in st.session_state.demo_messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    prompt = st.chat_input("Ask a question about the fictional demo cohort")
    if prompt:
        if configured:
            try:
                from agent.runtime import ask_agent

                answer = asyncio.run(ask_agent(prompt))
            except Exception as exc:
                st.warning(f"Optional agent unavailable ({type(exc).__name__}); using the offline demo response.")
                answer = answer_demo_question(prompt, cohort)
        else:
            answer = answer_demo_question(prompt, cohort)
        st.session_state.demo_messages.extend([
            {"role": "user", "content": prompt},
            {"role": "assistant", "content": answer},
        ])
        st.rerun()


st.title("🎮 Player Behavior Intelligence")
st.sidebar.success("DEMO MODE · SYNTHETIC DATA")
page = st.sidebar.radio("Explore", ("Game Health", "Behavior Intelligence", "Analytics Demo"))
cohort = get_cohort()
if page == "Game Health":
    render_dashboard(cohort)
elif page == "Behavior Intelligence":
    render_behavior(cohort)
else:
    render_analyst(cohort)
