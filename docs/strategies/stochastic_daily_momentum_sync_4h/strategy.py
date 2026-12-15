"""Rules of the stochastic daily momentum sync on 4-hour bars.

`signals(bars)` returns the position wanted after the close of each bar: +1 long, -1 short, 0 flat.
The closed daily slow stochastic gives the momentum regime; the 4h stochastic alignment above or
below 50 on relative-volume participation gives the state.
"""
import polars as pl

from trading_engine import mtf

BASE = "4h"
HIGHER = "1d"
STOCH_PERIOD = 14
SMOOTH_K = 3
SMOOTH_D = 3
VOLUME_FLOOR = 0.8


def _stochastic(period: int = STOCH_PERIOD, smooth_k: int = SMOOTH_K, smooth_d: int = SMOOTH_D):
    lowest = pl.col("low").rolling_min(period)
    highest = pl.col("high").rolling_max(period)
    span = highest - lowest
    raw_k = pl.when(span > 0).then((pl.col("close") - lowest) / span * 100.0).otherwise(50.0)
    k = raw_k.rolling_mean(smooth_k)
    d = k.rolling_mean(smooth_d)
    return k, d


def _daily_indicator(series: pl.DataFrame) -> pl.DataFrame:
    k, d = _stochastic()
    return series.select(
        k.alias("k_1d"),
        d.alias("d_1d"),
        (k - d).alias("k_minus_d_1d"),
    )


def _indicators(bars: pl.DataFrame) -> pl.DataFrame:
    daily = mtf.on_closed(bars, BASE, HIGHER, _daily_indicator, prefix="")
    k, d = _stochastic()
    mean_volume = pl.col("volume").rolling_mean(24)
    intraday = bars.select(
        k.alias("k_4h"),
        d.alias("d_4h"),
        (k - d).alias("k_minus_d_4h"),
        pl.when(mean_volume > 0).then(pl.col("volume") / mean_volume).otherwise(None).alias("rel_volume_24_4h"),
        pl.when(mean_volume > 0).then(pl.col("volume").rolling_mean(3) / mean_volume).otherwise(None).alias("volume_trend_3_4h"),
    )
    return pl.concat([daily, intraday], how="horizontal")


def signals(bars: pl.DataFrame) -> pl.DataFrame:
    if bars.height == 0:
        return pl.DataFrame({"side": pl.Series([], dtype=pl.Int64)})
    frame = _indicators(bars).with_columns(
        (
            (pl.col("k_minus_d_1d") > 0).fill_null(False)
            & (pl.col("k_minus_d_4h") > 0).fill_null(False)
            & (pl.col("k_4h") > 50).fill_null(False)
            & (pl.col("volume_trend_3_4h") >= VOLUME_FLOOR).fill_null(False)
        ).alias("long_state"),
        (
            (pl.col("k_minus_d_1d") < 0).fill_null(False)
            & (pl.col("k_minus_d_4h") < 0).fill_null(False)
            & (pl.col("k_4h") < 50).fill_null(False)
            & (pl.col("volume_trend_3_4h") >= VOLUME_FLOOR).fill_null(False)
        ).alias("short_state"),
    )
    side = (
        pl.when(pl.col("long_state")).then(1)
        .when(pl.col("short_state")).then(-1)
        .otherwise(0)
        .cast(pl.Int64)
        .alias("side")
    )
    return frame.select(side)
