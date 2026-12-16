"""Feature families of gold_hma_trend_volume_4h (ML4T ch08).

One function per family in setup.yaml, same name. Bars of ONE symbol sorted by ts; same rows back;
causal windows only. Indicators are computed on traded 4h bars (positive activity volume), never on
flat closed-session bars, and joined back on the timestamp grid so flat rows stay null.

Hull Moving Average: HMA(n) = WMA_m(2 * WMA_{n/2}(x) - WMA_n(x)) with m = round(sqrt(n)). All
weighted moving averages use the most recent n observations only, so the value is causal.
"""
from __future__ import annotations

import math

import numpy as np
import polars as pl

HMA_LENGTH = 24
SLOPE_LAG = 6
VOL_SHORT = 3
VOL_LONG = 24


def _traded(bars: pl.DataFrame) -> pl.DataFrame:
    return bars.filter(pl.col("volume") > 0).sort("ts")


def _attach(bars: pl.DataFrame, features: pl.DataFrame) -> pl.DataFrame:
    keys = bars.select("ts")
    return keys.join(features, on="ts", how="left", maintain_order="left").select(
        [c for c in features.columns if c != "ts"]
    )


def _wma_weights(length: int) -> np.ndarray:
    w = np.arange(1, length + 1, dtype=float)
    return w / w.sum()


def _wma_expr(length: int) -> pl.Expr:
    weights = _wma_weights(length)
    return pl.col("hma_raw_4h").rolling_map(
        lambda s: float(np.dot(s.to_numpy().astype(float), weights)), length
    )


def _wma_close(length: int) -> pl.Expr:
    weights = _wma_weights(length)
    return pl.col("close").rolling_map(
        lambda s: float(np.dot(s.to_numpy().astype(float), weights)), length
    )


def hma_trend(bars: pl.DataFrame) -> pl.DataFrame:
    """Distance to the 24-traded-bar Hull MA and its 6-bar percent slope."""
    traded = _traded(bars)
    if traded.is_empty():
        return bars.select(
            pl.lit(None, dtype=pl.Float64).alias("hma_dist_24_4h"),
            pl.lit(None, dtype=pl.Float64).alias("hma_slope_6_4h"),
        )
    m = int(round(math.sqrt(HMA_LENGTH)))
    computed = traded.with_columns(
        (2.0 * _wma_close(HMA_LENGTH // 2) - _wma_close(HMA_LENGTH)).alias("hma_raw_4h")
    ).with_columns(
        _wma_expr(m).alias("hma_24_4h")
    ).with_columns(
        pl.when(pl.col("hma_24_4h") > 0)
        .then((pl.col("close") / pl.col("hma_24_4h") - 1.0) * 100.0)
        .otherwise(None)
        .alias("hma_dist_24_4h"),
        pl.when(pl.col("hma_24_4h").shift(SLOPE_LAG) > 0)
        .then((pl.col("hma_24_4h") / pl.col("hma_24_4h").shift(SLOPE_LAG) - 1.0) * 100.0)
        .otherwise(None)
        .alias("hma_slope_6_4h"),
    ).select("ts", "hma_dist_24_4h", "hma_slope_6_4h")
    return _attach(bars, computed)


def volume_participation(bars: pl.DataFrame) -> pl.DataFrame:
    """3-traded-bar vs 24-traded-bar activity volume ratio."""
    traded = _traded(bars)
    if traded.is_empty():
        return bars.select(pl.lit(None, dtype=pl.Float64).alias("vol_ratio_3_24_4h"))
    mean_long = pl.col("volume").rolling_mean(VOL_LONG)
    out = traded.select(
        "ts",
        pl.when(mean_long > 0)
        .then(pl.col("volume").rolling_mean(VOL_SHORT) / mean_long)
        .otherwise(None)
        .alias("vol_ratio_3_24_4h"),
    )
    return _attach(bars, out)
