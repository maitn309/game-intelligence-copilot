# Player Behavior Intelligence — Synthetic Demo

A small, local-first portfolio demo for exploring how deterministic analytics and an optional AI assistant can work together. The app generates fictional activity data at runtime; it does not connect to a warehouse or load any player dataset.

> **DEMO MODE:** Every row and metric shown by this application is synthetic and illustrative. It is not a result about a real game or player population.

## Features

- Reproducible fictional cohort generator (seed `20261207`); no identifiers and no saved dataset.
- Retention-style overview with a Wilson 95% interval.
- Activity-band comparisons, daily activity summaries, exploratory feature associations, and rule-based segments.
- Generic experiment prompts clearly labeled as ideas, not estimated treatment effects.
- Offline question router that invokes deterministic analytics without an API key.
- Optional Google ADK/Gemini chat using the user's own environment key.
- No BigQuery client, production credentials, or network access in the default path.

## Architecture

```text
Streamlit UI ──> offline question router ──> six deterministic demo functions
      │                                          ▲
      └─ optional key-gated Google ADK agent ────┘
                                                 │
                              fixed-seed synthetic cohort generator
```

The demo data schema is newly designed and contains only generated activity counts and a generated binary example outcome. See [ARCHITECTURE.md](ARCHITECTURE.md), [METHODOLOGY.md](METHODOLOGY.md), and [RESULTS.md](RESULTS.md).

## Setup

Python 3.11 or newer is recommended. From this directory:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Run offline

```bash
streamlit run app.py
```

No `.env` file, credentials, BigQuery access, or network connection is needed for the offline demo. The app creates its synthetic cohort in memory on first use.

## Tests

```bash
python -m pytest -q
```

## Optional Gemini / Google ADK

Install the extra dependency set:

```bash
python -m pip install -r requirements-agent.txt
```

Set a key in the process environment before launch (the application does not load `.env` files):

```bash
export GEMINI_API_KEY='your-own-key'
streamlit run app.py
```

The optional agent can only call the same synthetic demo functions. Without a key, the offline router remains available. API usage is subject to the user's Google account terms and charges.

## Privacy and limitations

- The generator has no account IDs, device fields, dates, source events, or external data inputs.
- Synthetic rates, associations, segments, and experiment prompts have no empirical meaning.
- Associations are not causal evidence; experiment prompts require prospective controlled evaluation.
- Nothing is written as a dataset file by the app. Do not add real datasets, logs, screenshots containing secrets, or credentials to this directory.
- No open-source license is included. Confirm ownership and permission before selecting one.

## Screenshots

There are no screenshots in this package yet. See [screenshots/README.md](screenshots/README.md) for capture and review guidance.
