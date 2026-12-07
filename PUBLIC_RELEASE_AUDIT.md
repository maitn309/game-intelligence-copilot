# Public Release Audit

**Scope:** The independent synthetic demo in this directory only. The original private project was not modified or used as a source for the demo adapter. The application never opens `.env` files.

## Proposed public files

```text
.env.example
.gitignore
.streamlit/config.toml
ARCHITECTURE.md
METHODOLOGY.md
PUBLIC_RELEASE_AUDIT.md
README.md
RESULTS.md
agent/agent.py
agent/runtime.py
analytics/__init__.py
analytics/synthetic_data.py
analytics/tools.py
app.py
requirements-agent.txt
requirements.txt
screenshots/README.md
tests/test_analytics.py
tests/test_app.py
```

This is the exact proposed staging list. Nothing has been staged, committed, or published.

## Excluded from the proposed release

- `.env`, credentials, environment directories, scanner binaries, temporary scan reports, caches, and `.DS_Store`.
- All datasets, player-level records, logs, notebooks, snapshots, model artifacts, and screenshots. No such content is in the proposed list.
- Private M0–M7 source, SQL, schemas, business definitions, and empirical findings.
- Git history: this `public-release/` directory has no Git repository or history to scan.

## Implementation and validation

- The app generates fictional activity data in memory using a fixed seed; it writes no cohort file and includes no player identifiers.
- Six newly written functions provide retention summary, segment comparison, activity trajectory, feature associations, rule-based segment discovery, and generic experiment prompts.
- Offline chat dispatches to all six functions without API credentials. Google ADK is optional and uses the user's own environment key; no live Gemini request was made.
- Environment: Python 3.11.17 with dependencies installed from `requirements.txt`.
- Automated tests: **19 passed** (`.venv/bin/python -m pytest -q -p no:cacheprovider --basetemp .scan/pytest-tmp`).
- Live local app check: Streamlit started with API-key variables unset; health endpoint returned `ok` and the page returned HTTP 200.

## Security scans

- Gitleaks **8.30.1** and TruffleHog **3.100.1** were downloaded into ignored `.tools/`; each binary archive matched its official release checksum file.
- Both scanners ran on a temporary copy of only the 19 proposed public files. TruffleHog verification was disabled to prevent credential verification requests.
- Gitleaks: **0 findings**. TruffleHog: **0 findings**.
- Path-only privacy checks found no machine-specific paths, known private cloud resource references, personal contact/name matches, or private player-schema identifiers.
- The proposed files contain no CSV, Parquet, notebook, log, or image files. `screenshots/` contains only capture guidance.
- `.env` was not read, scanned, copied, or printed. It is excluded by `.gitignore`; `.env.example` contains only an empty optional key placeholder.
- Ignore-rule verification in a disposable local check: `.env`, `.env.local`, `.venv/`, `.scan/`, and `.tools/` are ignored; `.env.example` is allowed.

## Ownership and release limits

- The proposed source and demo text are independently authored for this synthetic package; no private implementation or dataset is included.
- No LICENSE is included. License selection remains an owner decision; the current task did not authorize adding one.
- This work prepares a local candidate only. Do not publish until the owner reviews this staging list and confirms any desired licensing terms.
