"""BacktestEngine — drives the strategy simulation loop over historical candles."""

from __future__ import annotations

import logging
from decimal import Decimal

from signum_backtest.adapter import BacktestAdapter
from signum_backtest.data_loader import DataLoader
from signum_backtest.reporter import PerformanceReporter
from signum_backtest.types import BacktestResult

logger = logging.getLogger(__name__)


class BacktestEngine:
    """Simulates a strategy over historical OHLCV data.

    Usage::

        adapter = BacktestAdapter(initial_equity=Decimal("1000000"))
        loader = MyCsvLoader("btc_jpy_4h.csv")
        engine = BacktestEngine(strategy=my_manager, adapter=adapter, loader=loader)
        result = await engine.run()
        print(PerformanceReporter.format_report(result))
    """

    def __init__(
        self,
        strategy: object,
        adapter: BacktestAdapter,
        loader: DataLoader,
        initial_equity: Decimal = Decimal("1000000"),
    ) -> None:
        self._strategy = strategy
        self._adapter = adapter
        self._loader = loader
        self._initial_equity = initial_equity
        self._reporter = PerformanceReporter()

    async def run(self) -> BacktestResult:
        """Run the full backtest loop and return performance metrics."""
        logger.info("BacktestEngine starting")
        candle_count = 0

        async for candle in self._loader:
            self._adapter.set_current_candle(candle)

            # Feed candle to strategy if it implements process_candle
            if hasattr(self._strategy, "process_candle"):
                try:
                    await self._strategy.process_candle(candle)
                except Exception as exc:
                    logger.warning("Strategy error on candle %s: %s", candle.open_time, exc)

            candle_count += 1

        logger.info("BacktestEngine finished — %d candles processed", candle_count)
        return self._reporter.compute(
            self._adapter.orders,
            initial_equity=self._initial_equity,
        )
