from __future__ import annotations

import pandas as pd

from trading_system.rules.base import Rule


class EmaCrossoverRule(Rule):
    """Placeholder rule: fires when EMA(9) crosses above EMA(21) on the latest closed bar.

    Replace this with your actual Pine Script logic, translated 1:1 into pandas.
    """

    id = "ema_crossover"
    min_bars = 22

    def evaluate(self, df: pd.DataFrame) -> bool:
        if len(df) < self.min_bars:
            return False

        ema_fast = df["close"].ewm(span=9, adjust=False).mean()
        ema_slow = df["close"].ewm(span=21, adjust=False).mean()

        prev_diff = ema_fast.iloc[-2] - ema_slow.iloc[-2]
        cur_diff = ema_fast.iloc[-1] - ema_slow.iloc[-1]

        return prev_diff <= 0 and cur_diff > 0
