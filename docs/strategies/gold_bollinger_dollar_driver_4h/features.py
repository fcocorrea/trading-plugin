"""Feature families of gold_bollinger_dollar_driver_4h (ML4T ch08 + cross-asset context).

One function per family in setup.yaml, same name. Bars of ONE symbol sorted by ts; same rows back;
causal windows only. Gold indicators are computed on traded 4h bars (positive activity volume) and
joined back on the timestamp grid so flat rows stay null. The dollar_driver family loads the
EURUSDc reference bars at the 4h cadence from the bars_1m store only up to the last timestamp of
the received gold bars (truncated histories truncate the reference series too), joins on the close
timestamp and computes return momentum and rolling correlation of returns only.
"""
from __future__ import annotations

from datetime import timedelta

import polars as pl

from trading_engine import catalog
from trading_engine.data.load import load_bars

BB_WINDOW = 20
BB_K = 2.0
PCTB_DELTA = 3
VOL_SHORT = 3
VOL_LONG = 24
REF_SYMBOL = "EURUSDc"
REF_CADENCE = timedelta(hours=4)
CORR_WINDOW = 60
EUR_MOM_LAG = 6

_REF_CACHE: dict[tuple, pl.DataFrame] = {}


def _traded(bars: pl.DataFrame) -> pl.DataFrame:
    return bars.filter(pl.col("volume") > 0).sort("ts")


def _attach(bars: pl.DataFrame, features: pl.DataFrame) -> pl.DataFrame:
    keys = bars.select("ts")
    return keys.join(features, on="ts", how="left", maintain_order="left").select([c for c in features.columns if c != "ts"])


def _load_reference(first_ts, last_ts) -> pl.DataFrame:
    """EURUSDc 4h bars from the bars_1m store between one cadence before first_ts and last_ts."""
    start_day = (first_ts - REF_CADENCE).date()
    end_day = (last_ts - REF_CADENCE).date() + timedelta(days=1)
    key = (start_day, end_day)
    if key not in _REF_CACHE:
        res = catalog.resolve(REF_SYMBOL)
        bars, _, _ = load_bars(res, start_day, end_day, "time", REF_CADENCE)
        _REF_CACHE[key] = bars
    ref = _REF_CACHE[key]
    return ref.filter((pl.col("ts") >= first_ts - REF_CADENCE) & (pl.col("ts") <= last_ts)).sort("ts")


def bollinger_trend(bars: pl.DataFrame) -> pl.DataFrame:
    """Bollinger %B (20-bar, 2 sigma) and its 3-bar change on traded 4h bars."""
    traded = _traded(bars)
    if traded.is_empty():
        return bars.select(
            pl.lit(None, dtype=pl.Float64).alias("pctb_20_4h"),
            pl.lit(None, dtype=pl.Float64).alias("pctb_delta_3_4h"),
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
        (pl.col("pctb_20_4h") - pl.col("pctb_20_4h").shift(PCTB_DELTA)).alias("pctb_delta_3_4h")
    ).select("ts", "pctb_20_4h", "pctb_delta_3_4h")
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


def dollar_driver(bars: pl.DataFrame) -> pl.DataFrame:
    """EURUSD 6-traded-bar return and 60-observation gold-EURUSD return correlation, aligned by close."""
    empty = bars.select(
        pl.lit(None, dtype=pl.Float64).alias("eurusd_ret_6_4h"),
        pl.lit(None, dtype=pl.Float64).alias("eurusd_corr_60_4h"),
    )
    if bars.is_empty():
        return empty
    gold_traded = _traded(bars).select("ts", "close")
    if gold_traded.is_empty():
        return empty
    ref = _load_reference(bars["ts"].min(), bars["ts"].max())
    eur = ref.filter(pl.col("volume") > 0).sort("ts").select("ts", pl.col("close").alias("eur_close"))
    if eur.is_empty():
        return empty
    eur = eur.with_columns(
        ((pl.col("eur_close") / pl.col("eur_close").shift(EUR_MOM_LAG) - 1.0) * 100.0).alias("eurusd_ret_6_4h")
    )
    paired = gold_traded.join(eur.select("ts", "eur_close"), on="ts", how="inner", maintain_order="left")
    paired = paired.with_columns(
        (pl.col("close") / pl.col("close").shift(1) - 1.0).alias("g_ret"),
        (pl.col("eur_close") / pl.col("eur_close").shift(1) - 1.0).alias("e_ret"),
    )
    mean_g = pl.col("g_ret").rolling_mean(CORR_WINDOW)
    mean_e = pl.col("e_ret").rolling_mean(CORR_WINDOW)
    mean_ge = (pl.col("g_ret") * pl.col("e_ret")).rolling_mean(CORR_WINDOW)
    std_g = pl.col("g_ret").rolling_std(CORR_WINDOW, ddof=1)
    std_e = pl.col("e_ret").rolling_std(CORR_WINDOW, ddof=1)
    denom = std_g * std_e
    paired = paired.with_columns(
        pl.when(denom > 0).then((mean_ge - mean_g * mean_e) / denom).otherwise(None).alias("eurusd_corr_60_4h")
    )
    features = paired.select("ts", "eurusd_corr_60_4h").join(
        eur.select("ts", "eurusd_ret_6_4h"), on="ts", how="left", maintain_order="left"
    )
    aligned = gold_traded.select("ts").join(features, on="ts", how="left", maintain_order="left")
    keys = bars.select("ts")
    return keys.join(aligned, on="ts", how="left", maintain_order="left").select(
        "eurusd_ret_6_4h", "eurusd_corr_60_4h"
    )


