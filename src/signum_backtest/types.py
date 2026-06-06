"""Shared data types for signum-backtest."""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from datetime import datetime


@dataclass(frozen=True)
class Candle:
    """Single OHLCV candle."""

    pair: str
    open_time: datetime
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    volume: Decimal
    interval: str  # e.g. "4h", "1h"


@dataclass
class SimulatedOrder:
    """A simulated order placed by BacktestAdapter."""

    order_id: str
    pair: str
    side: str          # "buy" | "sell"
    size: Decimal
    price: Decimal     # fill price (close of trigger candle)
    timestamp: datetime
    order_type: str = "market"


@dataclass
class BacktestResult:
    """Aggregate performance result of a backtest run."""

    total_trades: int = 0
    winning_trades: int = 0
    losing_trades: int = 0
    total_pnl: Decimal = field(default_factory=Decimal)
    max_drawdown: Decimal = field(default_factory=Decimal)
    sharpe_ratio: float = 0.0
    start_equity: Decimal = field(default_factory=lambda: Decimal("1000000"))
    end_equity: Decimal = field(default_factory=Decimal)

    @property
    def win_rate(self) -> float:
        if self.total_trades == 0:
            return 0.0
        return self.winning_trades / self.total_trades
