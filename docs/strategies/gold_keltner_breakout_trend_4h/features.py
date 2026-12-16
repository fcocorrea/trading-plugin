"""Feature families of gold_keltner_breakout_trend_4h (ML4T ch08).

One function per family in setup.yaml, same name. Bars of ONE symbol sorted by ts; same rows back;
causal windows only. Indicators are computed on traded 4h bars (positive activity volume), never on
flat closed-session bars, and joined back on the timestamp grid so flat rows stay null.
"""
from __future__ import annotations

import polars as pl

EMA_SPAN = 10
ATR_PERIOD = 10
BAND_MULT = 1.2
VOL_SHORT = 3
VOL_LONG = 24


def _traded(bars: pl.DataFrame) -> pl.DataFrame:
    return bars.filter(pl.col("volume") > 0).sort("ts")


def _attach(bars: pl.DataFrame, features: pl.DataFrame) -> pl.DataFrame:
    keys = bars.select("ts")
    return keys.join(features, on="ts", how="left", maintain_order="left").select([c for c in features.columns if c != "ts"])


def _true_range() -> pl.Expr:
    previous = pl.col("close").shift(1)
    return pl.max_horizontal(
        pl.col("high") - pl.col("low"),
        (pl.col("high") - previous).abs(),
        (pl.col("low") - previous).abs(),
    )


def keltner_breakout(bars: pl.DataFrame) -> pl.DataFrame:
    """Keltner upper-band distance in ATR units and distance from the EMA10 middle line."""
    traded = _traded(bars)
    if traded.is_empty():
        return bars.select(
            pl.lit(None, dtype=pl.Float64).alias("keltner_upper_dist_4h"),
            pl.lit(None, dtype=pl.Float64).alias("ema_dist_10_4h"),
        )
    ema = pl.col("close").ewm_mean(span=EMA_SPAN, adjust=False, min_samples=EMA_SPAN)
    atr = _true_range().rolling_mean(ATR_PERIOD)
    out = traded.with_columns(ema.alias("ema_10_4h"), atr.alias("atr_10_4h")).with_columns(
        pl.when(pl.col("atr_10_4h") > 0)
        .then((pl.col("close") - (pl.col("ema_10_4h") + BAND_MULT * pl.col("atr_10_4h"))) / pl.col("atr_10_4h"))
        .otherwise(None)
        .alias("keltner_upper_dist_4h"),
        pl.when(pl.col("ema_10_4h") > 0)
        .then(pl.col("close") / pl.col("ema_10_4h") - 1.0)
        .otherwise(None)
        .alias("ema_dist_10_4h"),
    ).select("ts", "keltner_upper_dist_4h", "ema_dist_10_4h")
    return _attach(bars, out)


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

