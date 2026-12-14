"""Read stored, validated trades for research.

The range is half-open, [start, end), like every period of an experiment: the day of `end` is not
read. A day without a Parquet file or without a manifest entry stops the load, because silently
researching a hole is worse than not running at all.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta
from pathlib import Path

import polars as pl

from ..bars import aggregate_time_bars, complete_time_bars, regroup_bars
from ..catalog import Resolved
from ..core.errors import DataValidationError, UnimplementedError
from ..core.timeutil import day_bounds_us
from . import store


def _as_date(value: date | datetime) -> date:
    """Experiments carry UTC datetimes; storage is keyed by UTC day."""
    return value.date() if isinstance(value, datetime) else value


BARS_STREAM = "bars_1m"


def _stored_days(res: Resolved, start: date | datetime, end: date | datetime,
                 stream: str = "trades") -> tuple[list[dict], list[Path], int, int]:
    """Manifest entries and Parquet paths of the days in [start, end), refusing a range with holes,
    and the bounds of the range in epoch microseconds."""
    first_day, last_day = _as_date(start), _as_date(end)
    if last_day <= first_day:
        raise DataValidationError(f"empty range [{start}, {end}): the end must be after the start")
    wanted = [first_day + timedelta(days=i) for i in range((last_day - first_day).days)]
    by_day = store.manifest_by_day(store.manifest_path(res.source_id, res.market_id, res.symbol, stream))

    entries, missing, paths = [], [], []
    for day in wanted:
        path = store.day_path(res.source_id, res.market_id, res.symbol, stream, day)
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
            f"--start ... --end ...{'' if stream == 'trades' else ' --stream ' + stream}` first"
        )
    start_us, _ = day_bounds_us(first_day)
    end_us, _ = day_bounds_us(last_day)
    return entries, paths, start_us, end_us


def load_trades(res: Resolved, start: date | datetime, end: date | datetime) -> tuple[pl.DataFrame, list[dict]]:
    """Trades for [start, end) plus the manifest entries of the days used, in day order."""
    entries, paths, start_us, end_us = _stored_days(res, start, end)
    trades = (
        pl.concat([store.read_day(path) for path in paths])
        .filter((pl.col("ts_exchange_us") >= start_us) & (pl.col("ts_exchange_us") < end_us))
        .sort("ts_exchange_us")
    )
    return trades, entries


def load_bars(res: Resolved, start: date | datetime, end: date | datetime, bar_type: str,
              cadence: timedelta) -> tuple[pl.DataFrame, list[dict], int]:
    """Bars for [start, end), the manifest entries of the days used and the number of trades (ticks) read.

    Equal to `build_bars(load_trades(...))`, but a day at a time: only one day of trades is in memory,
    which is what lets months of a liquid symbol fit. A day is the unit because a cadence that divides
    24 hours never splits a bar across two days. When the days are not stored as trades but as
    one-minute bars (`fetch --stream bars_1m`), the bars are regrouped from those."""
    if bar_type != "time":
        raise UnimplementedError(f"bar_type '{bar_type}' is not implemented yet; only time bars exist")
    if timedelta(days=1) % cadence:
        raise UnimplementedError(f"cadence {cadence} does not divide a day: bars cannot be built day by day")
    try:
        entries, paths, start_us, end_us = _stored_days(res, start, end, "trades")
    except DataValidationError as trades_error:
        if "empty range" in str(trades_error):
            raise
        try:
            return _load_bars_from_minutes(res, start, end, cadence)
        except DataValidationError as bars_error:
            raise DataValidationError(f"{trades_error}. The {BARS_STREAM} store does not cover it either: {bars_error}") from bars_error
    aggregated, n_trades, has_notional = [], 0, True
    for path in paths:
        day = store.read_day(path).filter(
            (pl.col("ts_exchange_us") >= start_us) & (pl.col("ts_exchange_us") < end_us)
        )
        if day.is_empty():
            continue
        n_trades += day.height
        has_notional = has_notional and day["quote_volume"].null_count() < day.height
        aggregated.append(aggregate_time_bars(day, cadence))
    if not aggregated:
        raise DataValidationError(f"{res.symbol}: no trades to build bars")
    bars = complete_time_bars(pl.concat(aggregated).sort("ts"), res.symbol, cadence, has_notional)
    return bars, entries, n_trades


def _load_bars_from_minutes(res: Resolved, start: date | datetime, end: date | datetime,
                            cadence: timedelta) -> tuple[pl.DataFrame, list[dict], int]:
    entries, paths, _, _ = _stored_days(res, start, end, BARS_STREAM)
    minutes = pl.concat([store.read_day(path) for path in paths])
    has_notional = minutes["quote_volume"].null_count() < minutes.height
    bars = complete_time_bars(regroup_bars(minutes, cadence), res.symbol, cadence, has_notional)
    return bars, entries, int(minutes["n_trades"].sum())
