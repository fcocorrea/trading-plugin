"""Feature families of gold_ichimoku_cloud_trend_4h (ML4T ch08).

One function per family in setup.yaml, same name. Bars of ONE symbol sorted by ts; same rows back;
causal windows only. Indicators are computed on traded 4h bars (positive activity volume), never on
flat closed-session bars, and joined back on the timestamp grid so flat rows stay null.

Ichimoku 9/26/52: Tenkan-sen and Kijun-sen are midpoints of rolling high-low ranges; the cloud
visible now is built from the spans computed 26 traded bars earlier (a backward shift of the raw
span series), so no future value is used.
"""
from __future__ import annotations

import polars as pl

TENKAN = 9
KIJUN = 26
SPAN_B = 52
CLOUD_SHIFT = 26
VOL_SHORT = 3
VOL_LONG = 24


def _traded(bars: pl.DataFrame) -> pl.DataFrame:
    return bars.filter(pl.col("volume") > 0).sort("ts")


def _attach(bars: pl.DataFrame, features: pl.DataFrame) -> pl.DataFrame:
    keys = bars.select("ts")
    return keys.join(features, on="ts", how="left", maintain_order="left").select(
        [c for c in features.columns if c != "ts"]
    )


def _midpoint(window: int) -> pl.Expr:
    return (pl.col("high").rolling_max(window) + pl.col("low").rolling_min(window)) / 2.0


def ichimoku_trend(bars: pl.DataFrame) -> pl.DataFrame:
    """Tenkan-Kijun spread, causal cloud distance and Kijun distance on traded 4h bars."""
    traded = _traded(bars)
    if traded.is_empty():
        return bars.select(
            pl.lit(None, dtype=pl.Float64).alias("tenkan_kijun_spread_4h"),
            pl.lit(None, dtype=pl.Float64).alias("kumo_dist_4h"),
            pl.lit(None, dtype=pl.Float64).alias("price_kijun_dist_4h"),
        )
    out = traded.with_columns(
        _midpoint(TENKAN).alias("tenkan_4h"),
        _midpoint(KIJUN).alias("kijun_4h"),
        _midpoint(SPAN_B).alias("span_b_raw_4h"),
    ).with_columns(
        ((pl.col("tenkan_4h") + pl.col("kijun_4h")) / 2.0).alias("span_a_raw_4h"),
    ).with_columns(
        pl.col("span_a_raw_4h").shift(CLOUD_SHIFT).alias("senkou_a_now_4h"),
        pl.col("span_b_raw_4h").shift(CLOUD_SHIFT).alias("senkou_b_now_4h"),
    ).with_columns(
        pl.max_horizontal("senkou_a_now_4h", "senkou_b_now_4h").alias("kumo_top_4h"),
    ).with_columns(
        pl.when(pl.col("close") > 0)
        .then((pl.col("tenkan_4h") - pl.col("kijun_4h")) / pl.col("close") * 100.0)
        .otherwise(None)
        .alias("tenkan_kijun_spread_4h"),
        pl.when(pl.col("kumo_top_4h") > 0)
        .then((pl.col("close") / pl.col("kumo_top_4h") - 1.0) * 100.0)
        .otherwise(None)
        .alias("kumo_dist_4h"),
        pl.when(pl.col("kijun_4h") > 0)
        .then((pl.col("close") / pl.col("kijun_4h") - 1.0) * 100.0)
        .otherwise(None)
        .alias("price_kijun_dist_4h"),
    ).select("ts", "tenkan_kijun_spread_4h", "kumo_dist_4h", "price_kijun_dist_4h")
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
