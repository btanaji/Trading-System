"""MCP server exposing the live scanner state as tools for Claude (or any MCP client)."""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from trading_system import config, storage
from trading_system.scanner import Scanner

mcp = FastMCP("tradingview-watchlist-scanner")

# set by main.py before the server starts serving requests
_scanner: Scanner | None = None


def bind_scanner(scanner: Scanner) -> None:
    global _scanner
    _scanner = scanner


@mcp.tool()
def list_watchlist() -> dict:
    """Return the configured watchlist symbols and the rules (Pine Script setups) run against them."""
    return config.load_watchlist()


@mcp.tool()
def current_matches(rule_id: str | None = None) -> list[dict]:
    """Symbols currently matching a setup (still true as of the last closed 1m bar).

    Args:
        rule_id: optionally filter to one rule id, e.g. "ema_crossover".
    """
    if _scanner is None:
        return []
    return _scanner.current_matches(rule_id)


@mcp.tool()
def signal_history(limit: int = 50, rule_id: str | None = None, symbol: str | None = None) -> list[dict]:
    """Past signal events (every time a rule fired for a symbol), most recent first."""
    return storage.recent_signals(limit=limit, rule_id=rule_id, symbol=symbol)


if __name__ == "__main__":
    mcp.run()
