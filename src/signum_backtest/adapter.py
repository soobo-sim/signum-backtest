"""BacktestAdapter — ExchangeAdapter implementation for paper/simulation trading.

Simulates order execution using candle close prices.
No real API calls are made.
"""

from __future__ import annotations

import asyncio
import uuid
from collections.abc import Callable
from datetime import datetime
from decimal import Decimal
from typing import Any

from signum_backtest.types import Candle, SimulatedOrder


class BacktestAdapter:
    """Simulated exchange adapter for backtesting.

    Fills orders at the close price of the candle that triggered the signal.
    """

    def __init__(self, initial_equity: Decimal = Decimal("1000000")) -> None:
        self._equity = initial_equity
        self._orders: list[SimulatedOrder] = []
        self._current_candle: Candle | None = None
        self._on_fill: Callable[[SimulatedOrder], None] | None = None

    # ── Context manager ──────────────────────────────────────────────────────

    async def __aenter__(self) -> BacktestAdapter:
        return self

    async def __aexit__(self, *args: Any) -> None:
        pass

    async def connect(self) -> None:
        pass

    async def disconnect(self) -> None:
        pass

    # ── Candle injection ─────────────────────────────────────────────────────

    def set_current_candle(self, candle: Candle) -> None:
        """Called by BacktestEngine before each candle is processed."""
        self._current_candle = candle

    # ── Order simulation ─────────────────────────────────────────────────────

    async def create_order(
        self,
        pair: str,
        side: str,
        size: Decimal,
        order_type: str = "market",
        price: Decimal | None = None,
    ) -> SimulatedOrder:
        """Simulate order fill at current candle close price."""
        if self._current_candle is None:
            raise RuntimeError("No candle set — call set_current_candle() first")

        fill_price = price if price and order_type == "limit" else self._current_candle.close
        order = SimulatedOrder(
            order_id=str(uuid.uuid4()),
            pair=pair,
            side=side,
            size=size,
            price=fill_price,
            timestamp=self._current_candle.open_time,
            order_type=order_type,
        )
        self._orders.append(order)
        if self._on_fill:
            self._on_fill(order)
        return order

    async def cancel_order(self, order_id: str) -> bool:
        return True

    async def get_ticker(self, pair: str) -> dict[str, Decimal]:
        if self._current_candle is None:
            raise RuntimeError("No candle set")
        return {"ask": self._current_candle.close, "bid": self._current_candle.close}

    async def get_balance(self) -> dict[str, Decimal]:
        return {"JPY": self._equity, "BTC": Decimal("0")}

    # ── Order history ─────────────────────────────────────────────────────────

    @property
    def orders(self) -> list[SimulatedOrder]:
        return list(self._orders)
