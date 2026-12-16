"""Rules of the gold Hull Moving Average trend on 4-hour bars (long-only swing).

`signals(bars)` returns the position wanted after the close of each bar: +1 long, 0 flat.
A close above a rising 24-traded-bar Hull Moving Average with volume participation latches a long
state on traded 4h bars until a close falls below the HMA; the state is masked to bars whose close
timestamp (next bar open) is inside the OTC CFD session.
"""
from __future__ import annotations

import math

import numpy as np
import polars as pl

HMA_LENGTH = 24
SLOPE_LAG = 6
VOL_SHORT = 3
VOL_LONG = 24
VOL_MIN = 1.0


def _wma(x: np.ndarray, length: int) -> np.ndarray:
    out = np.full(len(x), np.nan)
    w = np.arange(1, length + 1, dtype=float)
    w /= w.sum()
    for i in range(length - 1, len(x)):
        out[i] = float(np.dot(x[i - length + 1:i + 1], w))
    return out


def _hma(x: np.ndarray, length: int) -> np.ndarray:
    half = _wma(x, length // 2)
    full = _wma(x, length)
    raw = 2.0 * half - full
    m = int(round(math.sqrt(length)))
    out = np.full(len(x), np.nan)
    w = np.arange(1, m + 1, dtype=float)
    w /= w.sum()
    start = length - 1 + m - 1
    for i in range(start, len(x)):
        out[i] = float(np.dot(raw[i - m + 1:i + 1], w))
    return out


def _executable(ts: pl.Expr) -> pl.Expr:
    """True when the next bar's open time (`ts`, the decision close) is inside the OTC session."""
    weekday = ts.dt.weekday().cast(pl.Int32)
    minute_of_day = ts.dt.hour().cast(pl.Int32) * 60 + ts.dt.minute().cast(pl.Int32)
    minute_of_week = (weekday - 1) * 1440 + minute_of_day
    open_minute = 6 * 1440 + 22 * 60
    close_minute = 4 * 1440 + 21 * 60
    in_week = (minute_of_week >= open_minute) | (minute_of_week < close_minute)
    in_break = (minute_of_day >= 21 * 60) & (minute_of_day < 22 * 60)
    return in_week & ~in_break


def _state_table(bars: pl.DataFrame) -> pl.DataFrame:
    """Latched long state on traded 4h bars, before the session mask."""
    traded = bars.filter(pl.col("volume") > 0).sort("ts")
    close = traded["close"].to_numpy().astype(float)
    hma = _hma(close, HMA_LENGTH)
    dist = np.full(len(close), np.nan)
    slope = np.full(len(close), np.nan)
    valid = np.isfinite(hma) & (hma > 0)
    dist[valid] = (close[valid] / hma[valid] - 1.0) * 100.0
    for i in range(SLOPE_LAG, len(close)):
        if np.isfinite(hma[i]) and np.isfinite(hma[i - SLOPE_LAG]) and hma[i - SLOPE_LAG] > 0:
            slope[i] = (hma[i] / hma[i - SLOPE_LAG] - 1.0) * 100.0
    vol_ratio = traded.select(
        pl.when(pl.col("volume").rolling_mean(VOL_LONG) > 0)
        .then(pl.col("volume").rolling_mean(VOL_SHORT) / pl.col("volume").rolling_mean(VOL_LONG))
        .otherwise(None)
        .alias("vr")
    )["vr"].to_numpy()
    in_long = False
    state: list[int] = []
    for i in range(len(close)):
        if in_long:
            if np.isfinite(dist[i]) and dist[i] < 0:
                in_long = False
        else:
            entry = (
                np.isfinite(dist[i]) and dist[i] > 0
                and np.isfinite(slope[i]) and slope[i] > 0
                and np.isfinite(vol_ratio[i]) and vol_ratio[i] >= VOL_MIN
            )
            if entry:
                in_long = True
        state.append(1 if in_long else 0)
    return traded.select("ts", pl.Series("state_side", state, dtype=pl.Int64))


def _indicators(bars: pl.DataFrame) -> pl.DataFrame:
    computed = _state_table(bars)
    attached = bars.select("ts", "volume").join(computed, on="ts", how="left", maintain_order="left")
    allowed = (pl.col("volume") > 0) & _executable(pl.col("ts"))
    return attached.select(
        pl.when(allowed).then(pl.col("state_side").fill_null(0)).otherwise(0).cast(pl.Int64).alias("side")
    )


def signals(bars: pl.DataFrame) -> pl.DataFrame:
    if bars.height == 0:
        return pl.DataFrame({"side": pl.Series([], dtype=pl.Int64)})
    return _indicators(bars)
