from __future__ import annotations

import datetime as dt
import sqlite3
from contextlib import contextmanager

from trading_system import config

_SCHEMA = """
CREATE TABLE IF NOT EXISTS signals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    symbol TEXT NOT NULL,
    rule_id TEXT NOT NULL,
    bar_time TEXT NOT NULL,
    fired_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_signals_symbol ON signals(symbol);
CREATE INDEX IF NOT EXISTS idx_signals_rule ON signals(rule_id);
"""


@contextmanager
def _conn():
    conn = sqlite3.connect(config.DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    with _conn() as c:
        c.executescript(_SCHEMA)


def record_signal(symbol: str, rule_id: str, bar_time: dt.datetime) -> None:
    with _conn() as c:
        c.execute(
            "INSERT INTO signals (symbol, rule_id, bar_time, fired_at) VALUES (?, ?, ?, ?)",
            (symbol, rule_id, bar_time.isoformat(), dt.datetime.now(dt.timezone.utc).isoformat()),
        )


def recent_signals(limit: int = 50, rule_id: str | None = None, symbol: str | None = None) -> list[dict]:
    query = "SELECT * FROM signals"
    clauses, params = [], []
    if rule_id:
        clauses.append("rule_id = ?")
        params.append(rule_id)
    if symbol:
        clauses.append("symbol = ?")
        params.append(symbol)
    if clauses:
        query += " WHERE " + " AND ".join(clauses)
    query += " ORDER BY id DESC LIMIT ?"
    params.append(limit)

    with _conn() as c:
        rows = c.execute(query, params).fetchall()
        return [dict(r) for r in rows]
