# GitHub Copilot Instructions — signum-backtest

## Repository Purpose

`signum-backtest` provides historical simulation and performance reporting for
[signum-strategy](https://github.com/soobo-sim/signum-strategy) strategies.

```
signum-engine (Protocol)
       ↑
signum-strategy (strategies)  ←  BacktestEngine feeds candles to strategy
       ↑
signum-backtest (this repo)  ←  DataLoader, BacktestAdapter, PerformanceReporter
```

## Stack

| Layer | Technology |
|-------|-----------|
| Language | Python ≥ 3.12 |
| Strategy | signum-strategy (GmoCoinTrendManager, etc.) |
| Test framework | `pytest` + `pytest-asyncio` |
| Linter | `ruff` |
| Build backend | `hatchling` |

## Directory Structure

```
signum-backtest/
├── src/
│   └── signum_backtest/
│       ├── __init__.py
│       ├── engine.py         ← BacktestEngine
│       ├── data_loader.py    ← DataLoader Protocol
│       ├── adapter.py        ← BacktestAdapter (simulated exchange)
│       ├── reporter.py       ← PerformanceReporter (PnL, Sharpe, MDD)
│       ├── types.py          ← Candle, SimulatedOrder, BacktestResult
│       └── catalog/          ← PatternCatalog (JSON Lines store)
├── tests/
├── .github/
│   ├── agents/
│   │   ├── implementor.agent.md
│   │   └── validator.agent.md
│   ├── copilot-instructions.md
│   └── workflows/
├── pyproject.toml
└── README.md
```

## Key Rules

- `BacktestAdapter` fills orders at candle close — no live exchange calls ever
- `DataLoader` is a Protocol — implementors provide CSV, DB, or in-memory feeds
- `PerformanceReporter` is pure computation — no I/O
- `PatternCatalog` uses JSON Lines format — one case per line
