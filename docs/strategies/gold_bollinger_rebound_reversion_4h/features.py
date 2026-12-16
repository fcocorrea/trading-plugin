"""Feature families of gold_bollinger_rebound_reversion_4h (ML4T ch08).

One function per family in setup.yaml, same name. Bars of ONE symbol sorted by ts; same rows back;
causal windows only. Indicators are computed on traded 4h bars (positive activity volume), never on
flat closed-session bars, and joined back on the timestamp grid so flat rows stay null.
"""
from __future__ import annotations

import polars as pl

BB_WINDOW = 20
BB_K = 2.0
VOL_SHORT = 3
VOL_LONG = 24


def _traded(bars: pl.DataFrame) -> pl.DataFrame:
    return bars.filter(pl.col("volume") > 0).sort("ts")


def _attach(bars: pl.DataFrame, features: pl.DataFrame) -> pl.DataFrame:
    keys = bars.select("ts")
    return keys.join(features, on="ts", how="left", maintain_order="left").select(
        [c for c in features.columns if c != "ts"]
    )


def bollinger_channel(bars: pl.DataFrame) -> pl.DataFrame:
    """Bollinger %B (20-bar, 2 sigma) and its one-bar change on traded 4h bars."""
    traded = _traded(bars)
    if traded.is_empty():
        return bars.select(
            pl.lit(None, dtype=pl.Float64).alias("pctb_20_4h"),
            pl.lit(None, dtype=pl.Float64).alias("pctb_delta_1_4h"),
        )
    out = traded.with_columns(
        pl.col("close").rolling_mean(BB_WINDOW).alias("sma_20_4h"),
        pl.col("close").rolling_std(BB_WINDOW, ddof=1).alias("std_20_4h"),
    ).with_columns(
        pl.when(pl.col("std_20_4h") > 0)
        .then(
            (pl.col("close") - (pl.col("sma_20_4h") - BB_K * pl.col("std_20_4h")))
            / (2.0 * BB_K * pl.col("std_20_4h"))
        )
        .otherwise(None)
        .alias("pctb_20_4h")
    ).with_columns(
        (pl.col("pctb_20_4h") - pl.col("pctb_20_4h").shift(1)).alias("pctb_delta_1_4h")
    ).select("ts", "pctb_20_4h", "pctb_delta_1_4h")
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
