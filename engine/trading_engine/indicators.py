"""Indicators the engine itself depends on, public so that feature families and strategies read the
same values the backtest uses."""
from __future__ import annotations

import polars as pl

from .core.errors import TradingError


def atr(bars: pl.DataFrame, period: int) -> pl.Series:
    """ATR as the backtest sizes positions and places stops with it (the book's 02_exit_strategies.py):
    the mean true range over the last `period` bars that traded. A bar without trades is a filled-in
    flat bar whose true range of 0 would shrink the ATR, and with it the stops, in thin markets or over
    a closed session; it is skipped and the last value carries over it. Causal: row t reads rows <= t.
    Null until `period` traded bars exist. `period` is `volatility.period` of the risk profile."""
    if isinstance(period, bool) or not isinstance(period, int) or period < 1:
        raise TradingError(f"atr period must be a positive integer, not {period!r}")
    previous = pl.col("close").shift(1)
    true_range = pl.max_horizontal(
        pl.col("high") - pl.col("low"), (pl.col("high") - previous).abs(), (pl.col("low") - previous).abs(),
    )
    frame = bars.select(true_range.alias("tr"), (pl.col("volume") > 0).alias("traded")).with_row_index("row")
    traded = frame.filter(pl.col("traded")).select("row", pl.col("tr").rolling_mean(period).alias("atr"))
    aligned = frame.select("row").join(traded, on="row", how="left", maintain_order="left")
    return aligned["atr"].fill_nan(None).forward_fill().alias("atr")
