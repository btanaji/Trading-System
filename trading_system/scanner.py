"""Runs every registered rule against every symbol whenever a 1m bar closes."""

from __future__ import annotations

import datetime as dt
import logging
import threading

from trading_system import alerts, storage
from trading_system.bars import BarBuilder
from trading_system.rules import Rule

log = logging.getLogger(__name__)


class Scanner:
    def __init__(self, bars: BarBuilder, rules: list[Rule]):
        self.bars = bars
        self.rules = rules
        self._lock = threading.Lock()
        # latest known signal state per (symbol, rule_id), so MCP tools can read a live snapshot
        self.live_matches: dict[tuple[str, str], dt.datetime] = {}

    def on_bar_close(self, symbol: str, bar: dict) -> None:
        df = self.bars.dataframe(symbol)
        for rule in self.rules:
            try:
                fired = rule.evaluate(df)
            except Exception:
                log.exception("Rule %s failed on %s", rule.id, symbol)
                continue

            with self._lock:
                key = (symbol, rule.id)
                if fired:
                    self.live_matches[key] = bar["time"]
                else:
                    self.live_matches.pop(key, None)

            if fired:
                log.info("MATCH %s / %s at %s", symbol, rule.id, bar["time"])
                storage.record_signal(symbol, rule.id, bar["time"])
                alerts.send_telegram(f"[{rule.id}] {symbol} matched setup at {bar['time']} UTC")

    def current_matches(self, rule_id: str | None = None) -> list[dict]:
        with self._lock:
            items = list(self.live_matches.items())
        result = [
            {"symbol": s, "rule_id": r, "bar_time": t.isoformat()}
            for (s, r), t in items
            if rule_id is None or r == rule_id
        ]
        return sorted(result, key=lambda x: x["bar_time"], reverse=True)
