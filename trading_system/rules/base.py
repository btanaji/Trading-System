from __future__ import annotations

from abc import ABC, abstractmethod

import pandas as pd


class Rule(ABC):
    """One ported Pine Script setup. Implement `evaluate` to mirror the script's condition."""

    id: str = "base"
    min_bars: int = 2

    @abstractmethod
    def evaluate(self, df: pd.DataFrame) -> bool:
        """df has columns open/high/low/close indexed by bar close time, oldest first.
        Return True if the setup fires on the latest closed bar."""
        raise NotImplementedError
