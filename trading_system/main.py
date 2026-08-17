"""Starts the OANDA stream + scanner in a background thread, then serves the MCP server."""

from __future__ import annotations

import logging
import threading

from trading_system import config, mcp_server, storage
from trading_system.bars import BarBuilder
from trading_system.oanda_stream import OandaStreamer
from trading_system.rules import build_rules
from trading_system.scanner import Scanner

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")


def main() -> None:
    storage.init_db()
    watchlist = config.load_watchlist()
    symbols = watchlist["symbols"]
    rules = build_rules(watchlist["rules"])

    bars = BarBuilder()
    scanner = Scanner(bars, rules)
    mcp_server.bind_scanner(scanner)

    streamer = OandaStreamer(symbols, bars, on_bar_close=scanner.on_bar_close)
    thread = threading.Thread(target=streamer.run_forever, daemon=True)
    thread.start()

    mcp_server.mcp.run()


if __name__ == "__main__":
    main()
