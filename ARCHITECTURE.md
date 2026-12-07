# Architecture

This package is an independent, local synthetic demo. Its runtime graph is:

```mermaid
flowchart LR
  UI[Streamlit pages] --> OFF[Offline question router]
  UI -. optional key-gated .-> ADK[Google ADK agent]
  OFF --> TOOLS[Six deterministic demo analytics functions]
  ADK --> TOOLS
  TOOLS --> GEN[Fixed-seed in-memory generator]
```

## Data flow

`analytics.synthetic_data.make_synthetic_cohort()` creates a pandas table from a fixed NumPy random generator. The schema contains three example daily play-minute counts, three generic early-action counts, and one generated binary example outcome. It has no row identifier, personal information, real event schema, or production source.

`analytics.tools` validates the synthetic columns and computes aggregate outputs. The Streamlit UI calls those functions directly for each page. The offline analyst maps common question terms to the same functions. It does not parse SQL, access files, or call a service.

The optional ADK wrapper is imported only after a user supplies a process environment key and installs `requirements-agent.txt`. Its six tools regenerate the same fictional cohort and return aggregate JSON. The app itself never loads `.env` files.

## Operational boundaries

- Default execution is local and offline.
- No warehouse or external data client is included.
- No generated cohort is written to disk.
- The app's synthetic mode banner appears on all pages.
- Model-based prediction is outside this demo's scope.
