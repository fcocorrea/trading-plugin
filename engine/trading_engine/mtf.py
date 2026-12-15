"""Higher-timeframe views of the decision bars, for strategies that read the market at several scales.

The experiment declares ONE decision cadence, the entry timeframe: its bars are closed at every decision
and the ATR of the risk profile is measured on them. Larger timeframes are derived here from those same
bars, never loaded separately, so every value at row t uses rows <= t of the decision bars. Bars are
stamped with their close time, and a higher bar stamped T covers [T - higher, T) on the UTC grid, the
same convention as `bars.aggregate_time_bars`.

Two views of a higher timeframe, for a decision row t:
- `forming_bars`: the higher bar that contains t, aggregated up to and including t. It is not closed
  (its high, low, close and volume still change); it is what a trader sees on a live chart.
- `closed_bars`: the last higher bar that has already closed at t, held constant until the next close.
  When t is itself a higher close, that bar is the one that just closed.

`on_closed` runs an indicator on the series of closed higher bars (EMA, RSI, volume trend...) and aligns
the result to the decision rows, so the indicator reads only closed bars and never a repainting value.
Combine it with `forming_bars` when the strategy also wants the candle in progress.

A higher bar is complete only if every decision bar inside it exists. A bucket cut by the start of the
data is never reported as closed.
"""
from __future__ import annotations

from collections.abc import Callable

import polars as pl

from . import catalog
from .core.errors import TradingError

OHLCV = ("open", "high", "low", "close", "volume", "quote_volume", "buy_volume", "sell_volume", "n_trades")
_KEY = "__bucket"
_MICROS_PER_MINUTE = 60_000_000


def _minutes(timeframe: str) -> int:
    frames = catalog.load_timeframes()
    if timeframe not in frames:
        raise TradingError(f"timeframe '{timeframe}' is not in timeframes.yaml {sorted(frames)}")
    return int(frames[timeframe]["minutes"])


def _ratio(base: str, higher: str) -> tuple[int, int]:
    base_minutes, higher_minutes = _minutes(base), _minutes(higher)
    if higher_minutes <= base_minutes or higher_minutes % base_minutes:
        raise TradingError(
            f"higher timeframe '{higher}' must be a whole multiple of the decision timeframe '{base}' and larger than it"
        )
    return higher_minutes // base_minutes, higher_minutes


def _clock(higher_minutes: int) -> list[pl.Expr]:
    """Minutes since the epoch of each row, and the close of the higher bar that contains it."""
    minute = pl.col("ts").dt.epoch("us") // _MICROS_PER_MINUTE
    bucket = (minute + higher_minutes - 1) // higher_minutes * higher_minutes
    return [minute.alias("__minute"), bucket.alias(_KEY)]


def _columns(bars: pl.DataFrame) -> list[str]:
    return [c for c in OHLCV if c in bars.columns]


def _name(columns: list[str], prefix: str) -> list[pl.Expr]:
    return [pl.col(c).alias(f"{prefix}{c}") for c in columns]


def forming_bars(bars: pl.DataFrame, base: str, higher: str, prefix: str | None = None) -> pl.DataFrame:
    """The higher bar in progress at each decision row, as columns `<prefix>open`, `<prefix>high`, ...

    `<prefix>bars_in_bucket` counts the decision bars of the higher bar seen so far (1 on its first bar,
    the full ratio on its close). The default prefix is `<higher>_`.
    """
    _, higher_minutes = _ratio(base, higher)
    prefix = f"{higher}_" if prefix is None else prefix
    frame = bars.with_columns(_clock(higher_minutes))
    over = pl.col(_KEY)
    aggregates = []
    for c in _columns(bars):
        if c == "open":
            aggregates.append(pl.col("open").first().over(over))
        elif c == "high":
            aggregates.append(pl.col("high").cum_max().over(over))
        elif c == "low":
            aggregates.append(pl.col("low").cum_min().over(over))
        elif c == "close":
            aggregates.append(pl.col("close"))
        else:
            aggregates.append(pl.col(c).cum_sum().over(over).alias(c))
    aggregates.append(pl.col("close").cum_count().over(over).alias("bars_in_bucket"))
    out = frame.select(aggregates)
    return out.select(_name(out.columns, prefix))


def _closed_table(bars: pl.DataFrame, higher_minutes: int, ratio: int) -> pl.DataFrame:
    """Every complete higher bar, with its final OHLCV, keyed by the minute of its close."""
    aggregates = []
    for c in _columns(bars):
        if c == "open":
            aggregates.append(pl.col("open").first())
        elif c == "high":
            aggregates.append(pl.col("high").max())
        elif c == "low":
            aggregates.append(pl.col("low").min())
        elif c == "close":
            aggregates.append(pl.col("close").last())
        else:
            aggregates.append(pl.col(c).sum())
    aggregates.append(pl.len().alias("__count"))
    return (
        bars.with_columns(_clock(higher_minutes))
        .group_by(_KEY, maintain_order=True)
        .agg(aggregates)
        .filter(pl.col("__count") == ratio)
        .drop("__count")
        .sort(_KEY)
    )


def _last_closed_key(higher_minutes: int) -> pl.Expr:
    """The close of the last higher bar that is closed at each row: this row's bucket if the row is its close."""
    return pl.when(pl.col("__minute") == pl.col(_KEY)).then(pl.col(_KEY)).otherwise(pl.col(_KEY) - higher_minutes)


def _align(bars: pl.DataFrame, higher_minutes: int, table: pl.DataFrame) -> pl.DataFrame:
    keys = bars.with_columns(_clock(higher_minutes)).select(_last_closed_key(higher_minutes).alias(_KEY))
    return keys.join(table, on=_KEY, how="left", maintain_order="left").drop(_KEY)


def closed_bars(bars: pl.DataFrame, base: str, higher: str, prefix: str | None = None) -> pl.DataFrame:
    """The last closed higher bar at each decision row (null until the first complete higher bar closes)."""
    ratio, higher_minutes = _ratio(base, higher)
    prefix = f"{higher}_" if prefix is None else prefix
    aligned = _align(bars, higher_minutes, _closed_table(bars, higher_minutes, ratio))
    return aligned.select(_name(aligned.columns, prefix))


def on_closed(
    bars: pl.DataFrame,
    base: str,
    higher: str,
    indicator: Callable[[pl.DataFrame], pl.DataFrame],
    prefix: str | None = None,
) -> pl.DataFrame:
    """Run `indicator` on the series of closed higher bars and align its columns to the decision rows.

    `indicator` receives a DataFrame with `ts` (the close time of each higher bar) and the OHLCV columns
    of the complete higher bars, and returns a DataFrame with the same number of rows and one column per
    output. It must be causal on that series (row k uses higher bars <= k), as a feature family must be.
    At a decision row the output is that of the last closed higher bar.
    """
    ratio, higher_minutes = _ratio(base, higher)
    prefix = f"{higher}_" if prefix is None else prefix
    table = _closed_table(bars, higher_minutes, ratio)
    series = table.with_columns(
        pl.from_epoch(pl.col(_KEY) * _MICROS_PER_MINUTE, time_unit="us").dt.replace_time_zone("UTC").alias("ts")
    ).drop(_KEY)
    series = series.select("ts", *[c for c in series.columns if c != "ts"])
    result = indicator(series)
    if not isinstance(result, pl.DataFrame) or result.height != series.height:
        raise TradingError("the indicator must return a DataFrame with one row per closed higher bar")
    keyed = result.with_columns(table[_KEY].alias(_KEY))
    aligned = _align(bars, higher_minutes, keyed)
    return aligned.select(_name(aligned.columns, prefix))
