"""DataLoader Protocol — OHLCV candle feed interface for backtesting."""

from __future__ import annotations

from collections.abc import AsyncIterator
from typing import Protocol, runtime_checkable

from signum_backtest.types import Candle


@runtime_checkable
class DataLoader(Protocol):
    """Feeds OHLCV candles to the BacktestEngine.

    Implementors load historical data from CSV, DB, or any source and
    yield ``Candle`` events in chronological order.
    """

    def __aiter__(self) -> AsyncIterator[Candle]:
        """Iterate over candles in chronological order."""
        ...
