# AI Traveller

Describe a trip in plain words. A multi-agent LangGraph pipeline returns a day-by-day plan with a budget, which you can then refine or roll back.

[![CI](https://github.com/Hariom312003/Agentic-AI-Traveller/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Hariom312003/Agentic-AI-Traveller/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**[Live demo](https://agentic-ai-traveller-mnxaqh4vchmkjxdsxkbegz.streamlit.app/)**: free hosting that sleeps when idle, so the first load can take a minute.

<img src="docs/images/trip-plan.png" width="720" alt="Trip overview, summary and highlights for a four-day plan for Goa">

<sub>Screenshot of a local run in offline mode (no API keys), using the curated data for Goa.</sub>

## Why

A single prompt to an LLM tends to invent places, ignore the budget and forget what you asked for. This project splits planning into agents, grounds the planner in retrieved destination data, and checks the result before showing it.

## How it works

```mermaid
flowchart TD
    U([Trip request]) --> Q[Query<br/>safety + extraction]
    Q --> M[Memory<br/>preferences]
    M --> R[Retrieval<br/>destination data]
    R --> P[Planner]
    P --> B[Budget]
    B --> W[Rewards]
    W --> V{Validator}
    V -->|hard issues| P
    V --> E{Evaluator}
    E -->|score below 8.5| P
    E --> MU[Save preferences]
    MU --> S[Summary]
    S --> A([Plan + budget])
```

- **Validator** checks constraints such as duplicate activities (fuzzy matching) and sends the plan back to the planner when they fail.
- **Evaluator** is a rule-based score out of 10 for variety, route efficiency, interest match and budget. Retries are capped.
- **Refinement** runs a second, smaller graph (refine, validate, summarise) on the saved plan.

## Features

- Free-text requests or a structured form
- Curated data for 13 destinations, with Wikivoyage and Wikipedia retrieval for others
- Hybrid retrieval: BM25 and vector search fused with Reciprocal Rank Fusion, then a metadata rerank
- Day grouping by K-Means and nearest-neighbour ordering of stops (curated destinations)
- Provider failover with a circuit breaker across Gemini, Groq, OpenRouter, OpenAI and Anthropic
- Rule-based fallback planner, so the app runs with no API key
- Refine and roll back using SQLite checkpoints; remembers preferences between trips
- Map view, PDF export and an agent monitor page

Card offers in the rewards view are **illustrative examples**, not real offers.

## Tech stack

Python, LangGraph, FastAPI, Streamlit, ChromaDB, rank-bm25, RapidFuzz, Pydantic, SQLite, Folium, Docker, GitHub Actions.

## Quick start

You need Python 3.11 or newer.

```bash
git clone https://github.com/Hariom312003/Agentic-AI-Traveller.git
cd Agentic-AI-Traveller

python3 -m venv venv
source venv/bin/activate          # on Windows, use WSL
pip install -r requirements.txt

cp .env.example .env              # API keys are optional
./run.sh                          # API on :8000, UI on http://localhost:8501
```

Install the requirements before the first `./run.sh`. The script starts the UI after 30 seconds, which is not enough for a first-time install.

With Docker: `cp .env.example .env && docker compose up --build` (API on port 8010).

### Configuration

Set these in `.env` (all optional; see [`.env.example`](.env.example)):

| Variable | Purpose |
| --- | --- |
| `GEMINI_API_KEY`, `GROQ_API_KEY`, `OPENROUTER_API_KEY`, `OPENAI_API_KEY`, `ANTHROPIC_API_KEY` | LLM providers |
| `LLM_PROVIDER_PRIORITY` | Order in which providers are tried |
| `EMBEDDING_PROVIDER` | `local` (hashing vectorizer, default in `.env.example`), `gemini` or `openai` |

### Tests

```bash
EMBEDDING_PROVIDER=local pytest
```

## API

Interactive docs are at `/docs` on the API server.

| Method and path | Purpose |
| --- | --- |
| `POST /plan` | Create a plan from `raw_query` plus optional fields |
| `POST /refine` | Change an existing plan |
| `POST /rollback` | Return to an earlier version |
| `GET /memory/{user_id}` | Stored preferences |
| `GET /providers/status` | Provider and circuit-breaker state |
| `GET /health` | Health check |

```bash
curl -X POST http://localhost:8000/plan -H 'content-type: application/json' \
  -d '{"raw_query": "beaches and local food", "destination": "Goa", "duration_days": 4, "travelers_count": 2}'
```

## Project structure

```text
app.py, frontend/   Streamlit UI
src/agents/         One module per agent
src/graph/          LangGraph plan and refine graphs
src/rag/            Acquisition, chunking, hybrid retrieval
src/llm/            Provider router and circuit breaker
src/memory/         Preference memory
src/validation/     Input safety and plan checks
data/               Curated destinations
tests/              Test suite
docs/               Architecture, workflow, API and deployment notes
```

## Limitations and next steps

- Offline mode builds plans from curated data and templates. For destinations without curated data it can repeat activities, which the validator flags.
- Prices are estimates. There is no live booking, opening-hours or traffic data.
- The default local embeddings are lexical, not semantic.

## Documentation

[Architecture](docs/architecture.md) · [Workflow](docs/workflow.md) · [API](docs/api.md) · [Deployment](docs/deployment.md)

Licensed under [MIT](LICENSE).

**Author:** [Hariom Gupta](https://github.com/Hariom312003)
