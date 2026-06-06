"""Tests for signum-backtest core components."""

from __future__ import annotations

import asyncio
from datetime import datetime, timezone
from decimal import Decimal

import pytest

from signum_backtest.adapter import BacktestAdapter
from signum_backtest.engine import BacktestEngine
from signum_backtest.reporter import PerformanceReporter
from signum_backtest.types import BacktestResult, Candle, SimulatedOrder


def _candle(close: float = 10_000_000.0, ts: str = "2024-01-01") -> Candle:
    c = Decimal(str(close))
    return Candle(
        pair="btc_jpy",
        open_time=datetime.fromisoformat(ts).replace(tzinfo=timezone.utc),
        open=c,
        high=c * Decimal("1.01"),
        low=c * Decimal("0.99"),
        close=c,
        volume=Decimal("1.0"),
        interval="4h",
    )


# ── BacktestAdapter ──────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_adapter_fill_at_close():
    """Orders fill at current candle close price."""
    adapter = BacktestAdapter()
    candle = _candle(close=10_000_000.0)
    adapter.set_current_candle(candle)

    order = await adapter.create_order("btc_jpy", "buy", Decimal("0.001"))
    assert order.price == Decimal("10000000.0")
    assert order.side == "buy"


@pytest.mark.asyncio
async def test_adapter_no_candle_raises():
    """create_order raises without a candle set."""
    adapter = BacktestAdapter()
    with pytest.raises(RuntimeError, match="No candle set"):
        await adapter.create_order("btc_jpy", "buy", Decimal("0.001"))


# ── PerformanceReporter ──────────────────────────────────────────────────────

def test_reporter_winning_trade():
    """Single winning long trade reports positive PnL."""
    orders = [
        SimulatedOrder("o1", "btc_jpy", "buy", Decimal("0.01"), Decimal("5_000_000"), datetime.now(tz=timezone.utc)),
        SimulatedOrder("o2", "btc_jpy", "sell", Decimal("0.01"), Decimal("6_000_000"), datetime.now(tz=timezone.utc)),
    ]
    reporter = PerformanceReporter()
    result = reporter.compute(orders, initial_equity=Decimal("1_000_000"))
    assert result.total_trades == 1
    assert result.winning_trades == 1
    assert result.total_pnl > 0


def test_reporter_empty():
    """Empty order list returns zero metrics."""
    result = PerformanceReporter().compute([], Decimal("1_000_000"))
    assert result.total_trades == 0
    assert result.win_rate == 0.0


# ── BacktestEngine ───────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_engine_runs_empty_loader():
    """Engine completes successfully with no candles."""

    class EmptyLoader:
        def __aiter__(self):
            return self

        async def __anext__(self):
            raise StopAsyncIteration

    adapter = BacktestAdapter()
    engine = BacktestEngine(strategy=object(), adapter=adapter, loader=EmptyLoader())
    result = await engine.run()
    assert isinstance(result, BacktestResult)
    assert result.total_trades == 0


# ── PatternCatalog ───────────────────────────────────────────────────────────

def test_catalog_append_and_load(tmp_path):
    """PatternCatalog can append and reload cases."""
    from signum_backtest.catalog import PatternCatalog, PatternCase

    catalog = PatternCatalog(tmp_path / "catalog.jsonl")
    case = PatternCase(
        pattern_id="test-1",
        style="trend_following",
        pair="btc_jpy",
        start_time="2024-01-01T00:00:00",
        end_time="2024-01-05T00:00:00",
        outcome="win",
        pnl_pct=2.5,
    )
    catalog.append(case)
    loaded = catalog.load_all()
    assert len(loaded) == 1
    assert loaded[0].pattern_id == "test-1"
    assert loaded[0].outcome == "win"
