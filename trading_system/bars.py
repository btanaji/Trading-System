"""Aggregates streamed ticks into 1-minute OHLC bars per symbol."""

from __future__ import annotations

import datetime as dt
from collections import defaultdict, deque

import pandas as pd


class BarBuilder:
    """Keeps a rolling window of closed 1m bars plus the in-progress bar, per symbol."""

    def __init__(self, max_bars: int = 500):
        self.max_bars = max_bars
        self._closed: dict[str, deque] = defaultdict(lambda: deque(maxlen=max_bars))
        self._current: dict[str, dict] = {}

    @staticmethod
    def _minute_bucket(ts: dt.datetime) -> dt.datetime:
        return ts.replace(second=0, microsecond=0)

    def on_tick(self, symbol: str, price: float, ts: dt.datetime) -> dict | None:
        """Feed one tick. Returns the bar that just closed, if this tick started a new minute."""
        bucket = self._minute_bucket(ts)
        cur = self._current.get(symbol)
        closed_bar = None

        if cur is None:
            self._current[symbol] = {
                "time": bucket, "open": price, "high": price, "low": price, "close": price,
            }
            return None

        if bucket > cur["time"]:
            closed_bar = dict(cur)
            self._closed[symbol].append(closed_bar)
            self._current[symbol] = {
                "time": bucket, "open": price, "high": price, "low": price, "close": price,
            }
        else:
            cur["high"] = max(cur["high"], price)
            cur["low"] = min(cur["low"], price)
            cur["close"] = price

        return closed_bar

    def dataframe(self, symbol: str) -> pd.DataFrame:
        bars = list(self._closed.get(symbol, []))
        if not bars:
            return pd.DataFrame(columns=["time", "open", "high", "low", "close"])
        df = pd.DataFrame(bars)
        return df.set_index("time")
