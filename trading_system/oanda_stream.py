"""Streams live prices from OANDA's pricing stream and feeds them into a BarBuilder."""

from __future__ import annotations

import datetime as dt
import logging
from collections.abc import Callable

from oandapyV20 import API
from oandapyV20.endpoints.pricing import PricingStream
from oandapyV20.exceptions import V20Error

from trading_system import config
from trading_system.bars import BarBuilder

log = logging.getLogger(__name__)


def _parse_time(raw: str) -> dt.datetime:
    # OANDA timestamps look like "2024-01-01T12:00:00.123456789Z"
    raw = raw.split(".")[0] + "Z"
    return dt.datetime.strptime(raw, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)


class OandaStreamer:
    def __init__(self, symbols: list[str], bar_builder: BarBuilder,
                 on_bar_close: Callable[[str, dict], None] | None = None):
        self.symbols = symbols
        self.bars = bar_builder
        self.on_bar_close = on_bar_close
        self.api = API(
            access_token=config.OANDA_API_KEY,
            environment=config.OANDA_ENVIRONMENT,
        )

    def run_forever(self) -> None:
        """Blocking loop; reconnects automatically on stream drops."""
        params = {"instruments": ",".join(self.symbols)}
        while True:
            try:
                req = PricingStream(accountID=config.OANDA_ACCOUNT_ID, params=params)
                for msg in self.api.request(req):
                    if msg.get("type") != "PRICE":
                        continue
                    self._handle_price(msg)
            except V20Error:
                log.exception("OANDA stream error, reconnecting in 5s")
                import time
                time.sleep(5)
            except Exception:
                log.exception("Unexpected stream failure, reconnecting in 5s")
                import time
                time.sleep(5)

    def _handle_price(self, msg: dict) -> None:
        symbol = msg["instrument"]
        bid = float(msg["bids"][0]["price"])
        ask = float(msg["asks"][0]["price"])
        mid = (bid + ask) / 2
        ts = _parse_time(msg["time"])

        closed = self.bars.on_tick(symbol, mid, ts)
        if closed and self.on_bar_close:
            self.on_bar_close(symbol, closed)
