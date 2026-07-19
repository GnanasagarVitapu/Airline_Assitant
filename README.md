# AiroAI — Flight Ticket Price Assistant

A small assistant that answers flight ticket price queries based on a local SQLite database. It exposes a Gradio chat UI and uses an OpenAI-compatible client (configured via environment variables) to orchestrate tool calls that fetch prices from the database.

**Project:**
- **Purpose:**: Provide quick flight price lookups (source -> destination) via a conversational interface.
- **Language:**: Python
- **Interface:**: Gradio chat UI (launched by `assistant.py`).

**Files of interest:**
- **`assistant.py`**: Chat entrypoint that runs the Gradio interface and calls the model.
- **`tools.py`**: Tool definitions and `tool_loader` that formats tool responses for the model.
- **`db_manager.py`**: SQLite helper `fetch_flight_prices(source, destination)` used by tools.
- **`data/dataLoader.py`**: Loads `flight-price.xlsx` into a local SQLite database for testing/initial data.
- **`config.py`**: Loads environment variables and initializes the OpenAI-compatible client.
- **`requirements.txt`**: Python dependencies.
- **`env.example`**: Example environment variables (copy to `.env` and set secrets).

**Setup**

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

**Running the assistant**

From the project root run:

```bash
python assistant.py
```

This launches a Gradio chat UI. Ask queries like "What are ticket prices from Bangalore to Mumbai?" The assistant will call the `get_ticket_prices` tool and return formatted results from the SQLite DB.

**Environment variables**
- **`OPENROUTER_API_KEY`**: Your API key (set in `.env`).
- **`OPENROUTER_API_BASE_URL`**: API base URL (see `env.example`).
- **`DB_PATH`**: Path to SQLite DB (default in `env.example` is `data/airline_flight_prices.db`).
- **`MODEL_NAME`**: Model identifier used by the client.

**Troubleshooting**
- If the app errors on startup, verify `.env` values and that the DB file exists at `DB_PATH`.
- If no results are returned, open `data/airline_flight_prices.db` with `sqlite3` or a DB browser to confirm data.
- For API auth errors, double-check `OPENROUTER_API_KEY` and `OPENROUTER_API_BASE_URL`.