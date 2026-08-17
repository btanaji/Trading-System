# Trading-System

A watchlist scanner that streams live OANDA forex/metals prices, aggregates them into 1‑minute
bars, evaluates your Pine Script setups (ported to Python) against every symbol on each bar
close, and exposes the results as an MCP server plus Telegram alerts.

## How it works

1. `oanda_stream.py` opens OANDA's pricing WebSocket stream for the symbols in `watchlist.yaml`
   and feeds every tick into `bars.py`, which builds 1‑minute OHLC bars.
2. Whenever a bar closes, `scanner.py` runs each configured rule (in `trading_system/rules/`)
   against that symbol's bar history.
3. A match is stored in `signals.db` and pushed to Telegram; the scanner also keeps an in-memory
   "currently matching" snapshot per symbol/rule.
4. `mcp_server.py` exposes `list_watchlist`, `current_matches`, and `signal_history` as MCP tools
   so Claude (or any MCP client) can query live setup matches.

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env   # fill in OANDA_API_KEY, OANDA_ACCOUNT_ID, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID
```

Edit `watchlist.yaml` with your symbols (OANDA instrument names, e.g. `EUR_USD`, `XAU_USD`) and
which rules to run.

## Porting a Pine Script setup

Each rule lives in `trading_system/rules/<name>.py`, subclasses `Rule`, and implements
`evaluate(df) -> bool` where `df` is a pandas DataFrame of closed 1m bars (`open/high/low/close`,
oldest first). Translate your Pine Script's condition into pandas there — `ema_crossover.py` is
a placeholder example. Register the new rule in `trading_system/rules/__init__.py`'s `REGISTRY`
and add its id to `watchlist.yaml`.

## Running

```bash
python -m trading_system.main
```

This starts the live stream + scanner in the background and serves the MCP server over stdio.
Add it to your MCP client config (e.g. Claude Desktop / Claude Code) pointing at
`python -m trading_system.main`.
