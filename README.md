# AiroAI — LLM Tool-Calling Assistant for Flight Price Lookups

A conversational assistant that answers flight price, stop, and duration questions against a local SQLite database. Built with raw OpenAI-style function calling (no LangChain) to demonstrate the underlying tool-calling mechanics directly, orchestrating **two complementary tools** — a fast, safe fixed-parameter lookup and a flexible, guardrailed text-to-SQL fallback — fronted by a Gradio chat UI.

## How it works

```
User message
    │
    ▼
System prompt + conversation history → OpenRouter (OpenAI-compatible client)
    │
    ▼
Model decides: does this need a tool call?
    │
    ├─ Simple lookup (source, destination, optional stop filter)
    │       → get_ticket_prices tool → parameterized SQL → SQLite
    │
    └─ Open-ended question (price range, custom filters, etc.)
            → run_flight_query tool → LLM-generated SQL
              → validated against guardrails → SQLite (read-only)
    │
    ▼
Tool result (compact CSV/text, deduplicated + capped) → fed back to model
    │
    ▼
Model composes natural-language reply → Gradio chat UI
```

The loop supports **multiple tool calls per turn** and **multi-step chaining** (the model can call a tool, see the result, and decide to call another before replying).

## Tools

### 1. `get_ticket_prices(source, destination, max_stops=None)`
Fixed-parameter lookup for the common case. Runs a parameterized SQL query (`?` placeholders — no injection risk), sorted by price and capped at a fixed row count to control token usage. Used when the question maps cleanly to source/destination/stop filters.

### 2. `run_flight_query(sql_query)`
Handles open-ended questions a fixed schema can't anticipate — price thresholds, specific airlines, time-of-day preferences, and similar free-form filters. The model generates a `SELECT` statement, which is then executed under guardrails before touching the database:

- Only `SELECT` statements are permitted (checked before execution)
- Forbidden keywords (`DROP`, `DELETE`, `UPDATE`, `INSERT`, `ALTER`, `ATTACH`, `PRAGMA`, ...) are rejected even inside a nominally valid `SELECT`
- A `LIMIT` is enforced on every query regardless of what the model wrote
- Tested against adversarial prompts (e.g. "delete all records", "clean up duplicate entries") to confirm the model either refuses or the guardrail catches the resulting query

The model picks between the two tools based on the shape of the question — a structured lookup for common cases, the flexible path only when needed.

## Design decisions

- **SQLite** for simplicity and portability during development — no server to run, easy to inspect and reset.
- **OpenRouter** over a single vendor's SDK, to stay model-agnostic and avoid being locked into one provider's client library.
- **Raw OpenAI-style function calling instead of LangChain** — a deliberate choice to understand and control the tool-calling loop directly (message roles, `tool_call_id` round-trips, `finish_reason` handling) rather than have it abstracted away by a framework.
- **Tool responses are compact, delimited text (CSV-style with a single header row), not verbose JSON** — repeating key names per row wastes tokens with no benefit to the model; a flat table format parses just as reliably and costs less.
- **Filtering happens in SQL, not in the LLM's context.** An earlier version returned all matching rows and asked the model to filter/reason over them in free text — this was both unreliable (LLMs miscount/miss rows over larger text blocks) and expensive. One query on a popular route returned **850 duplicate rows and consumed ~25,000 tokens for a single tool response (97.6% of the total conversation)**. Fixed with `DISTINCT`, `ORDER BY Price ASC`, and a row `LIMIT`, cutting the response to a small, sorted, deduplicated set — token-accurate and dramatically cheaper.
- **Two tools instead of one growing parameter list** — rather than adding a new fixed parameter for every possible question shape (price range, time of day, airline, ...), open-ended questions are routed to a guardrailed SQL-generation tool instead, keeping the common-case tool simple and fast.

## Files of interest

- **`assistant.py`** — Chat entrypoint; runs the Gradio interface, drives the tool-calling loop (supports multiple tool calls and multi-step chaining per turn).
- **`tools.py`** — Tool schemas and `tool_loader`, which dispatches each tool call to its implementation and formats results for the model.
- **`db_manager.py`** — SQLite helpers: `fetch_flights_info` (parameterized lookup) and the guardrailed executor behind `run_flight_query`.
- **`data/dataLoader.py`** — Loads `flight-price.xlsx` into a local SQLite database, cleaning and deriving fields (departure hour/minute, duration hour/minute, numeric stop count) from the raw Kaggle dataset.
- **`config.py`** — Loads environment variables and initializes the OpenAI-compatible client.
- **`requirements.txt`** — Python dependencies.
- **`env.example`** — Example environment variables (copy to `.env` and set secrets).

## Setup

1. Create and activate a Python virtual environment (recommended):

```bash
python -m venv .venv
.\.venv\Scripts\activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Create a `.env` file from `env.example` and set your API key and base URL.

```bash
copy env.example .env
# then edit .env to set OPENROUTER_API_KEY and OPENROUTER_API_BASE_URL
```

4. Prepare the database:
   - If you already have `data/airline_flight_prices.db`, ensure `DB_PATH` in `.env` points to it.
   - To create the DB from sample Excel data, run the data loader from the `data` folder:

```bash
cd data
python dataLoader.py
# This creates `airline_flight_prices.db` in the `data` folder (or current directory).
```

   If the generated DB path differs from `DB_PATH` in `.env`, move or update the path accordingly.

## Running the assistant

From the project root run:

```bash
python assistant.py
```

This launches a Gradio chat UI. Try queries like:
- *"What are ticket prices from Bangalore to Mumbai?"* → routes to `get_ticket_prices`
- *"Show me flights under ₹8000 with at most 1 stop"* → routes to `run_flight_query`

## Environment variables

- **`OPENROUTER_API_KEY`** — Your API key (set in `.env`).
- **`OPENROUTER_API_BASE_URL`** — API base URL (see `env.example`).
- **`DB_PATH`** — Path to SQLite DB (default in `env.example` is `data/airline_flight_prices.db`).
- **`MODEL_NAME`** — Model identifier used by the client.

## Troubleshooting

- If the app errors on startup, verify `.env` values and that the DB file exists at `DB_PATH`.
- If no results are returned, open `data/airline_flight_prices.db` with `sqlite3` or a DB browser to confirm data.
- For API auth errors, double-check `OPENROUTER_API_KEY` and `OPENROUTER_API_BASE_URL`.

## Possible next steps

- Small evaluation harness — a fixed set of sample questions with expected tool routing / expected answers, run automatically to catch regressions.
- Tool-call logging (input, output, latency) for basic observability.
- Token/cost tracking per conversation.