"""PerformanceReporter — PnL, Sharpe ratio, and MDD calculation."""

from __future__ import annotations

import math
from decimal import Decimal

from signum_backtest.types import BacktestResult, SimulatedOrder


class PerformanceReporter:
    """Computes performance metrics from a list of simulated orders.

    Assumes alternating buy/sell pattern (one position at a time).
    """

    def compute(
        self,
        orders: list[SimulatedOrder],
        initial_equity: Decimal = Decimal("1000000"),
    ) -> BacktestResult:
        result = BacktestResult(start_equity=initial_equity, end_equity=initial_equity)
        if not orders:
            return result

        equity = float(initial_equity)
        peak = equity
        max_dd = 0.0
        pnl_list: list[float] = []

        # Pair up entries and exits
        entries: list[SimulatedOrder] = []
        for order in orders:
            if order.side in ("buy", "open_long", "open_short"):
                entries.append(order)
            elif entries:
                entry = entries.pop(0)
                if entry.side in ("buy", "open_long"):
                    trade_pnl = float((order.price - entry.price) * entry.size)
                else:
                    trade_pnl = float((entry.price - order.price) * entry.size)

                equity += trade_pnl
                pnl_list.append(trade_pnl)
                result.total_trades += 1
                if trade_pnl > 0:
                    result.winning_trades += 1
                else:
                    result.losing_trades += 1

                if equity > peak:
                    peak = equity
                dd = (peak - equity) / peak if peak > 0 else 0.0
                max_dd = max(max_dd, dd)

        result.total_pnl = Decimal(str(round(equity - float(initial_equity), 2)))
        result.end_equity = Decimal(str(round(equity, 2)))
        result.max_drawdown = Decimal(str(round(max_dd * 100, 2)))
        result.sharpe_ratio = self._sharpe(pnl_list)
        return result

    @staticmethod
    def _sharpe(pnl_list: list[float], risk_free: float = 0.0) -> float:
        if len(pnl_list) < 2:
            return 0.0
        n = len(pnl_list)
        mean = sum(pnl_list) / n
        variance = sum((x - mean) ** 2 for x in pnl_list) / (n - 1)
        std = math.sqrt(variance)
        if std == 0:
            return 0.0
        return round((mean - risk_free) / std * math.sqrt(252), 4)

    @staticmethod
    def format_report(result: BacktestResult) -> str:
        lines = [
            "=== Backtest Performance Report ===",
            f"  Total Trades   : {result.total_trades}",
            f"  Win Rate       : {result.win_rate:.1%}",
            f"  Total PnL      : {result.total_pnl:,.0f} JPY",
            f"  Max Drawdown   : {result.max_drawdown}%",
            f"  Sharpe Ratio   : {result.sharpe_ratio}",
            f"  Start Equity   : {result.start_equity:,.0f}",
            f"  End Equity     : {result.end_equity:,.0f}",
        ]
        return "\n".join(lines)
