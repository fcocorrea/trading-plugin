"""Bars built causally from normalized trades. A bar is stamped with its close time: the bar at t
covers trades in [t - cadence, t) and is known at t, which is the decision time.

Only time bars exist for now. Tick, volume and dollar bars (ML4T ch03) raise UnimplementedError.
"""
from __future__ import annotations

from datetime import timedelta

import polars as pl

from ..core.errors import DataValidationError, UnimplementedError

BAR_COLUMNS = (
    "symbol", "ts", "open", "high", "low", "close", "vwap",
    "volume", "quote_volume", "buy_volume", "sell_volume", "n_trades",
)


def _every(cadence: timedelta) -> str:
    return f"{int(cadence.total_seconds() // 60)}m"


def aggregate_time_bars(trades: pl.DataFrame, cadence: timedelta) -> pl.DataFrame:
    """Bars that have trades, stamped with their close time. No grid filling: the result is additive
    across trade chunks that do not split a bar (a day, for any cadence that divides 24 hours)."""
    every = _every(cadence)
    side = pl.col("aggressor_side")
    return (
        trades.lazy()
        .with_columns(pl.from_epoch("ts_exchange_us", time_unit="us").dt.replace_time_zone("UTC").alias("t"))
        .sort("t")
        .group_by_dynamic("t", every=every, closed="left", label="right")
        .agg(
            pl.col("price").first().alias("open"),
            pl.col("price").max().alias("high"),
            pl.col("price").min().alias("low"),
            pl.col("price").last().alias("close"),
            pl.col("size").sum().alias("volume"),
            pl.col("quote_volume").sum().alias("quote_volume"),
            pl.col("size").filter(side == "buy").sum().alias("buy_volume"),
            pl.col("size").filter(side == "sell").sum().alias("sell_volume"),
            pl.len().cast(pl.Int64).alias("n_trades"),
        )
        .rename({"t": "ts"})
        .collect()
    )


MINUTE = timedelta(minutes=1)
STORED_BAR_COLUMNS = (
    "ts", "open", "high", "low", "close", "volume", "quote_volume", "buy_volume", "sell_volume", "n_trades",
)


def minute_bars(trades: pl.DataFrame) -> pl.DataFrame:
    """One-minute bars with trades, in the form the bar store keeps. `n_trades` is the tick count of the
    minute, which stays available as a volume proxy where real volume does not exist. Without notional
    (tick volume) `quote_volume` is null, never a made-up zero."""
    bars = aggregate_time_bars(trades, MINUTE)
    if trades["quote_volume"].null_count() == trades.height:
        bars = bars.with_columns(pl.lit(None, dtype=pl.Float64).alias("quote_volume"))
    return bars.select(STORED_BAR_COLUMNS)


def regroup_bars(minutes: pl.DataFrame, cadence: timedelta) -> pl.DataFrame:
    """Bars of `cadence` from stored one-minute bars (stamped with their close), as `aggregate_time_bars`
    would give them from the trades. The cadence must be a whole number of minutes."""
    if cadence % MINUTE:
        raise UnimplementedError(f"cadence {cadence} is not a whole number of minutes")
    return (
        minutes.lazy()
        .with_columns((pl.col("ts") - pl.lit(MINUTE)).alias("t"))
        .sort("t")
        .group_by_dynamic("t", every=_every(cadence), closed="left", label="right")
        .agg(
            pl.col("open").first(), pl.col("high").max(), pl.col("low").min(), pl.col("close").last(),
            pl.col("volume").sum(), pl.col("quote_volume").sum(),
            pl.col("buy_volume").sum(), pl.col("sell_volume").sum(), pl.col("n_trades").sum(),
        )
        .rename({"t": "ts"})
        .collect()
    )


def time_bars(trades: pl.DataFrame, symbol: str, cadence: timedelta) -> pl.DataFrame:
    """Time bars on a complete grid. A bar without trades keeps the previous close as its
    open/high/low/close and has zero volume, so every decision time exists.

    With tick volume (no notional), `volume` counts ticks, and `quote_volume` and `vwap` are null:
    a feature that needs them yields nulls and its rows are dropped, never a made-up value."""
    if trades.is_empty():
        raise DataValidationError(f"{symbol}: no trades to build bars")
    has_notional = trades["quote_volume"].null_count() < trades.height
    return complete_time_bars(aggregate_time_bars(trades, cadence), symbol, cadence, has_notional)


def complete_time_bars(bars: pl.DataFrame, symbol: str, cadence: timedelta, has_notional: bool) -> pl.DataFrame:
    """Fill the grid of aggregated bars and derive the vwap."""
    every = _every(cadence)
    grid = pl.DataFrame({
        "ts": pl.datetime_range(bars["ts"].min(), bars["ts"].max(), interval=every, eager=True, time_zone="UTC"),
    })
    zero_filled = ("volume", "buy_volume", "sell_volume", "n_trades") + (("quote_volume",) if has_notional else ())
    vwap = (
        pl.when(pl.col("volume") > 0).then(pl.col("quote_volume") / pl.col("volume")).otherwise(pl.col("close"))
        if has_notional
        else pl.lit(None, dtype=pl.Float64)
    )
    filled = (
        grid.join(bars, on="ts", how="left")
        .with_columns(pl.col("close").forward_fill())
        .with_columns(
            [pl.col(c).fill_null(pl.col("close")) for c in ("open", "high", "low")]
            + [pl.col(c).fill_null(0) for c in zero_filled]
        )
        .with_columns(
            vwap.alias("vwap"),
            pl.lit(symbol).alias("symbol"),
        )
    )
    if not has_notional:
        filled = filled.with_columns(pl.lit(None, dtype=pl.Float64).alias("quote_volume"))
    return filled.select(BAR_COLUMNS)


def build_bars(trades: pl.DataFrame, symbol: str, bar_type: str, cadence: timedelta) -> pl.DataFrame:
    if bar_type != "time":
        raise UnimplementedError(f"bar_type '{bar_type}' is not implemented yet; only time bars exist")
    return time_bars(trades, symbol, cadence)
