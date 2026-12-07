import os
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest


APP_PATH = Path(__file__).resolve().parents[1] / "app.py"


@pytest.mark.parametrize("page", ["Game Health", "Behavior Intelligence", "Analytics Demo"])
def test_streamlit_pages_smoke_without_credentials(monkeypatch, page):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    app = AppTest.from_file(str(APP_PATH)).run()
    if page != "Game Health":
        app.sidebar.radio[0].set_value(page).run()
    assert not app.exception
    assert any("SYNTHETIC DATA" in str(item.value) for item in app.sidebar.success)


def test_offline_question_router_returns_synthetic_answer(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    app = AppTest.from_file(str(APP_PATH)).run()
    app.sidebar.radio[0].set_value("Analytics Demo").run()
    app.chat_input[0].set_value("What is the retention rate?").run()
    assert not app.exception
    assert any("synthetic cohort only" in str(item.value).lower() for item in app.markdown)
