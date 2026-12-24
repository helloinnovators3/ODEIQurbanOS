"""Deterministic synthetic backtesting foundation."""
from .engine import BacktestBar, BacktestResult, run_backtest

__all__ = ["BacktestBar", "BacktestResult", "run_backtest"]
