"""signum-backtest — Historical backtesting framework for signum-strategy."""

from importlib.metadata import version, PackageNotFoundError

try:
    __version__ = version("signum-backtest")
except PackageNotFoundError:
    __version__ = "0.0.0+dev"
