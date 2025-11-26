# Manifold Contest Bot

A Python bot that participates (simulated or real) in Manifold Markets for markets created by user `MikhailTal`.

Features
- Fetches active markets by `MikhailTal`.
- Produces forecasts using an optional LLM (OpenAI) or a fallback heuristic.
- Simulates trades with a bankroll and records PnL to `data/ledger.csv`.
- Optional real trading mode using a Manifold session token (see below).

Design Goals
- Focus trades only on `MikhailTal`'s markets.
- Keep code clean, modular, and easy to extend.
- Provide a clear simulation ledger for performance evaluation.

Quickstart

1. Create a Python venv and install dependencies:

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1; pip install -r requirements.txt
```

2. Optional environment variables:
- `MANIFOLD_SESSION`: Manifold session cookie (for real trades; required only if `REAL_TRADING=true`).
- `OPENAI_API_KEY`: If provided, the bot will use OpenAI to produce forecasts.
- `BOT_NAME`: Bot username used for logging (default: `ContestBot_MMKB3`).
- `START_BANKROLL`: Starting bankroll for simulation (default: `1000`).
- `REAL_TRADING`: `true` to enable placing real orders (default: `false`).

3. Run the bot (simulation by default):

```powershell
python -m src.bot
```

Repository Layout
- `src/manifold_client.py` — lightweight REST client for public Manifold endpoints and optional order placing.
- `src/strategy.py` — forecasting and position sizing logic.
- `src/bot.py` — main orchestrator, simulation ledger, CLI.

Notes
- This project is intended for contest use and demonstration. Use responsibly when enabling real trading.

Contributing
- PRs that improve forecasting, risk management, or that upstream useful changes to `microprediction/manifoldbot` are very welcome.
