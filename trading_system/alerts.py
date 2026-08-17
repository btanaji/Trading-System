from __future__ import annotations

import logging

import httpx

from trading_system import config

log = logging.getLogger(__name__)


def send_telegram(text: str) -> None:
    if not config.TELEGRAM_BOT_TOKEN or not config.TELEGRAM_CHAT_ID:
        log.warning("Telegram not configured, skipping alert: %s", text)
        return

    url = f"https://api.telegram.org/bot{config.TELEGRAM_BOT_TOKEN}/sendMessage"
    try:
        httpx.post(url, json={"chat_id": config.TELEGRAM_CHAT_ID, "text": text}, timeout=10)
    except Exception:
        log.exception("Failed to send Telegram alert")
