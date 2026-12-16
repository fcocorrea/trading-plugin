"""Feature families of gold_rolling_vwap_trend_4h (ML4T ch08).

One function per family in setup.yaml, same name. Bars of ONE symbol sorted by ts; same rows back;
causal windows only. Indicators are computed on traded 4h bars (positive activity volume), never on
flat closed-session bars, and joined back on the timestamp grid so flat rows stay null.
"""
from __future__ import annotations

import polars as pl

VWAP_WINDOW = 40
SLOPE_LAG = 6
VOL_SHORT = 3
VOL_LONG = 24


def _traded(bars: pl.DataFrame) -> pl.DataFrame:
    return bars.filter(pl.col("volume") > 0).sort("ts")


def _attach(bars: pl.DataFrame, features: pl.DataFrame) -> pl.DataFrame:
    keys = bars.select("ts")
    return keys.join(features, on="ts", how="left", maintain_order="left").select([c for c in features.columns if c != "ts"])


def rolling_vwap(bars: pl.DataFrame) -> pl.DataFrame:
    """Distance to the 40-traded-bar rolling VWAP and its 6-bar percent slope."""
    traded = _traded(bars)
    if traded.is_empty():
        return bars.select(
            pl.lit(None, dtype=pl.Float64).alias("vwap_dist_40_4h"),
            pl.lit(None, dtype=pl.Float64).alias("vwap_slope_6_4h"),
        )
    typical = (pl.col("high") + pl.col("low") + pl.col("close")) / 3.0
    pv = (typical * pl.col("volume")).rolling_sum(VWAP_WINDOW)
    vv = pl.col("volume").rolling_sum(VWAP_WINDOW)
    vwap = pl.when(vv > 0).then(pv / vv).otherwise(None)
    out = traded.with_columns(vwap.alias("vwap_40_4h")).with_columns(
        pl.when(pl.col("vwap_40_4h") > 0)
        .then((pl.col("close") / pl.col("vwap_40_4h") - 1.0) * 100.0)
        .otherwise(None)
        .alias("vwap_dist_40_4h"),
        pl.when(pl.col("vwap_40_4h").shift(SLOPE_LAG) > 0)
        .then((pl.col("vwap_40_4h") / pl.col("vwap_40_4h").shift(SLOPE_LAG) - 1.0) * 100.0)
        .otherwise(None)
        .alias("vwap_slope_6_4h"),
    ).select("ts", "vwap_dist_40_4h", "vwap_slope_6_4h")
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

