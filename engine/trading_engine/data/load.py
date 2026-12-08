"""Read stored, validated trades for research.

The range is half-open, [start, end), like every period of an experiment: the day of `end` is not
read. A day without a Parquet file or without a manifest entry stops the load, because silently
researching a hole is worse than not running at all.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta

import polars as pl

from ..catalog import Resolved
from ..core.errors import DataValidationError
from ..core.timeutil import day_bounds_us
from . import store


def _as_date(value: date | datetime) -> date:
    """Experiments carry UTC datetimes; storage is keyed by UTC day."""
    return value.date() if isinstance(value, datetime) else value


def load_trades(res: Resolved, start: date | datetime, end: date | datetime) -> tuple[pl.DataFrame, list[dict]]:
    """Trades for [start, end) plus the manifest entries of the days used, in day order."""
    first_day, last_day = _as_date(start), _as_date(end)
    if last_day <= first_day:
        raise DataValidationError(f"empty range [{start}, {end}): the end must be after the start")
    wanted = [first_day + timedelta(days=i) for i in range((last_day - first_day).days)]
    by_day = store.manifest_by_day(store.manifest_path(res.source_id, res.market_id, res.symbol, "trades"))

    entries, missing, paths = [], [], []
    for day in wanted:
        path = store.day_path(res.source_id, res.market_id, res.symbol, "trades", day)
        entry = by_day.get(day.isoformat())
        if entry is None or not path.exists():
            missing.append(day.isoformat())
            continue
        entries.append(entry)
        paths.append(path)
    if missing:
        preview = ", ".join(missing[:5])
        raise DataValidationError(
            f"{res.symbol}: {len(missing)} days missing between {first_day.isoformat()} and "
            f"{last_day.isoformat()} (first: {preview}); run `trading-engine fetch {res.symbol} "
            "--start ... --end ...` first"
        )

    start_us, _ = day_bounds_us(first_day)
    end_us, _ = day_bounds_us(last_day)
    trades = (
        pl.concat([store.read_day(path) for path in paths])
        .filter((pl.col("ts_exchange_us") >= start_us) & (pl.col("ts_exchange_us") < end_us))
        .sort("ts_exchange_us")
    )
    return trades, entries
