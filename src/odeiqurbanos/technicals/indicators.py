"""Deterministic completed-bar technical indicators for synthetic research.

No live feeds, strategy execution, order submission or trading authority.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal, InvalidOperation, localcontext
import re
from typing import Iterable


@dataclass(frozen=True)
class IndicatorPoint:
    event_time: datetime
    value: Decimal | None


@dataclass(frozen=True)
class IndicatorSeries:
    indicator: str
    period: int
    formula_version: str
    decision_cutoff_at: datetime
    points: tuple[IndicatorPoint, ...]


def _instant(value: object, field: str) -> datetime:
    if not isinstance(value, str):
        raise ValueError(f"{field} must be an ISO-8601 timestamp")
    try:
        result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field} must be a valid ISO-8601 timestamp") from exc
    if result.tzinfo is None or result.utcoffset() is None:
        raise ValueError(f"{field} must include a timezone")
    return result


def _decimal(value: object, field: str) -> Decimal:
    if not isinstance(value, str):
        raise ValueError(f"{field} must be a decimal string")
    try:
        result = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError(f"{field} must be a valid decimal string") from exc
    if (not result.is_finite() or result < 0
            or not re.fullmatch(r"(0|[1-9][0-9]*)(\.[0-9]+)?", value)):
        raise ValueError(f"{field} must be a canonical finite non-negative decimal")
    return result


def calculate_indicator(
    bars: Iterable[dict],
    *,
    indicator: str,
    period: int,
    decision_cutoff_at: str,
) -> IndicatorSeries:
    """Calculate SMA, EMA or Wilder RSI using only complete bars at/before cutoff.

    The returned series includes explicit None values during warm-up. Bars must
    be ordered oldest-to-newest, unique in event time and explicitly complete.
    """
    if not isinstance(indicator, str) or indicator not in {"SMA", "EMA", "RSI"}:
        raise ValueError("indicator must be SMA, EMA or RSI")
    if isinstance(period, bool) or not isinstance(period, int) or period < 1:
        raise ValueError("period must be a positive integer")
    if indicator in {"SMA", "EMA"} and period < 2:
        raise ValueError("SMA and EMA period must be at least 2")
    cutoff = _instant(decision_cutoff_at, "decision_cutoff_at")
    if isinstance(bars, (str, bytes, dict)):
        raise ValueError("bars must be an iterable of bar objects")
    rows = list(bars)
    if not rows:
        raise ValueError("at least one bar is required")

    parsed: list[tuple[datetime, Decimal]] = []
    previous: datetime | None = None
    for index, bar in enumerate(rows):
        if not isinstance(bar, dict) or set(bar) != {"event_time", "close", "is_complete"}:
            raise ValueError(f"bar {index} has missing or unknown fields")
        timestamp = _instant(bar["event_time"], f"bars[{index}].event_time")
        if previous is not None and timestamp <= previous:
            raise ValueError("bar timestamps must be strictly increasing")
        if timestamp > cutoff:
            raise ValueError("future bar leaks beyond decision cutoff")
        if bar["is_complete"] is not True:
            raise ValueError("incomplete bars are not permitted")
        close = _decimal(bar["close"], f"bars[{index}].close")
        parsed.append((timestamp, close))
        previous = timestamp

    closes = [value for _, value in parsed]
    values: list[Decimal | None] = [None] * len(closes)
    with localcontext() as ctx:
        ctx.prec = 28
        if indicator == "SMA":
            for i in range(period - 1, len(closes)):
                values[i] = sum(closes[i - period + 1:i + 1], Decimal(0)) / Decimal(period)
        elif indicator == "EMA":
            if len(closes) >= period:
                seed = sum(closes[:period], Decimal(0)) / Decimal(period)
                values[period - 1] = seed
                alpha = Decimal(2) / Decimal(period + 1)
                prior = seed
                for i in range(period, len(closes)):
                    prior = (closes[i] - prior) * alpha + prior
                    values[i] = prior
        else:
            if len(closes) > period:
                gains: list[Decimal] = []
                losses: list[Decimal] = []
                for left, right in zip(closes, closes[1:]):
                    change = right - left
                    gains.append(max(change, Decimal(0)))
                    losses.append(max(-change, Decimal(0)))
                avg_gain = sum(gains[:period], Decimal(0)) / Decimal(period)
                avg_loss = sum(losses[:period], Decimal(0)) / Decimal(period)

                def rsi(gain: Decimal, loss: Decimal) -> Decimal:
                    if gain == 0 and loss == 0:
                        return Decimal(50)
                    if loss == 0:
                        return Decimal(100)
                    relative = gain / loss
                    return Decimal(100) - (Decimal(100) / (Decimal(1) + relative))

                values[period] = rsi(avg_gain, avg_loss)
                for i in range(period + 1, len(closes)):
                    change_gain = gains[i - 1]
                    change_loss = losses[i - 1]
                    avg_gain = (avg_gain * Decimal(period - 1) + change_gain) / Decimal(period)
                    avg_loss = (avg_loss * Decimal(period - 1) + change_loss) / Decimal(period)
                    values[i] = rsi(avg_gain, avg_loss)

    return IndicatorSeries(
        indicator=indicator,
        period=period,
        formula_version="odeiq-indicators-1.0.0",
        decision_cutoff_at=cutoff,
        points=tuple(IndicatorPoint(event_time=timestamp, value=value)
                     for (timestamp, _), value in zip(parsed, values)),
    )
