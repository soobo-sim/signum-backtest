# signum-backtest

> ⚠️ 이 레포는 [soobo-sim/signum](https://github.com/soobo-sim/signum) 모노레포로 통합되어 archive될 예정입니다. 새로운 개발은 signum 레포에서 계속됩니다.

Historical backtesting framework for [signum-strategy](https://github.com/soobo-sim/signum-strategy) strategies.

## Architecture

```
BacktestEngine
  ├── DataLoader (Protocol)   ← feeds OHLCV candles
  ├── BacktestAdapter         ← simulates order fills at close price
  └── PerformanceReporter     ← PnL, Sharpe ratio, MDD
```

## Quick Start

```python
from decimal import Decimal
from signum_backtest.engine import BacktestEngine
from signum_backtest.adapter import BacktestAdapter
from signum_backtest.reporter import PerformanceReporter

adapter = BacktestAdapter(initial_equity=Decimal("1000000"))
engine = BacktestEngine(strategy=my_strategy, adapter=adapter, loader=my_loader)
result = await engine.run()
print(PerformanceReporter.format_report(result))
```

## Pattern Catalog

```python
from signum_backtest.catalog import PatternCatalog, PatternCase
from pathlib import Path

catalog = PatternCatalog(Path("catalog/patterns.jsonl"))
catalog.append(PatternCase(pattern_id="p1", style="trend_following", ...))
print(catalog.summary())
```

## Development

```bash
pip install -e ".[dev]"
pytest tests/ -m "not requires_api_key"
ruff check src/ tests/
```

## License

MIT
