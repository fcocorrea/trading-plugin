"""Rules of the gold Bollinger %B trend with dollar-driver confirmation on 4-hour bars.

`signals(bars)` returns the position wanted after the close of each bar: +1 long, 0 flat.
Gold features are computed on traded 4h bars; EURUSDc reference bars are loaded only up to the
last timestamp of the received gold bars and aligned by close timestamp. The long latch is masked
to bars whose close timestamp (next bar open) is inside the OTC CFD session.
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
PCTB_ON = 0.7
PCTB_OFF = 0.5
VOL_MIN = 1.0
REF_SYMBOL = "EURUSDc"
REF_CADENCE = timedelta(hours=4)
CORR_WINDOW = 60
CORR_ON = 0.2
CORR_OFF = 0.0
EUR_MOM_LAG = 6

_REF_CACHE: dict[tuple, pl.DataFrame] = {}


def _load_reference(first_ts, last_ts) -> pl.DataFrame:
    start_day = (first_ts - REF_CADENCE).date()
    end_day = (last_ts - REF_CADENCE).date() + timedelta(days=1)
    key = (start_day, end_day)
    if key not in _REF_CACHE:
        res = catalog.resolve(REF_SYMBOL)
        bars, _, _ = load_bars(res, start_day, end_day, "time", REF_CADENCE)
        _REF_CACHE[key] = bars
    ref = _REF_CACHE[key]
    return ref.filter((pl.col("ts") >= first_ts - REF_CADENCE) & (pl.col("ts") <= last_ts)).sort("ts")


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
    """Latched long state on traded 4h gold bars, before the session mask."""
    traded = bars.filter(pl.col("volume") > 0).sort("ts")
    if traded.is_empty():
        return bars.select("ts", pl.lit(0, dtype=pl.Int64).alias("state_side"))
    gold = traded.with_columns(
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
        (pl.col("pctb_20_4h") - pl.col("pctb_20_4h").shift(PCTB_DELTA)).alias("pctb_delta_3_4h"),
    ).with_columns(
        pl.when(pl.col("volume").rolling_mean(VOL_LONG) > 0)
        .then(pl.col("volume").rolling_mean(VOL_SHORT) / pl.col("volume").rolling_mean(VOL_LONG))
        .otherwise(None)
        .alias("vol_ratio_3_24_4h"),
    )
    ref = _load_reference(bars["ts"].min(), bars["ts"].max())
    eur = ref.filter(pl.col("volume") > 0).sort("ts").select("ts", pl.col("close").alias("eur_close"))
    eur = eur.with_columns(
        ((pl.col("eur_close") / pl.col("eur_close").shift(EUR_MOM_LAG) - 1.0) * 100.0).alias("eurusd_ret_6_4h")
    )
    paired = traded.select("ts", "close").join(eur.select("ts", "eur_close"), on="ts", how="inner", maintain_order="left")
    paired = paired.with_columns(
        (pl.col("close") / pl.col("close").shift(1) - 1.0).alias("g_ret"),
        (pl.col("eur_close") / pl.col("eur_close").shift(1) - 1.0).alias("e_ret"),
    )
    mean_g = pl.col("g_ret").rolling_mean(CORR_WINDOW)
    mean_e = pl.col("e_ret").rolling_mean(CORR_WINDOW)
    mean_ge = (pl.col("g_ret") * pl.col("e_ret")).rolling_mean(CORR_WINDOW)
    denom = pl.col("g_ret").rolling_std(CORR_WINDOW, ddof=1) * pl.col("e_ret").rolling_std(CORR_WINDOW, ddof=1)
    corr = paired.with_columns(
        pl.when(denom > 0).then((mean_ge - mean_g * mean_e) / denom).otherwise(None).alias("eurusd_corr_60_4h")
    ).select("ts", "eurusd_corr_60_4h")
    driver = corr.join(eur.select("ts", "eurusd_ret_6_4h"), on="ts", how="left", maintain_order="left")
    computed = gold.join(driver, on="ts", how="left", maintain_order="left")
    pctb = computed["pctb_20_4h"].to_list()
    delta = computed["pctb_delta_3_4h"].to_list()
    vol_ratio = computed["vol_ratio_3_24_4h"].to_list()
    eur_ret = computed["eurusd_ret_6_4h"].to_list()
    eur_corr = computed["eurusd_corr_60_4h"].to_list()
    in_long = False
    state: list[int] = []
    for i in range(computed.height):
        if in_long:
            if (pctb[i] is not None and pctb[i] < PCTB_OFF) or (eur_corr[i] is not None and eur_corr[i] < CORR_OFF):
                in_long = False
        else:
            entry = (
                pctb[i] is not None and pctb[i] > PCTB_ON
                and delta[i] is not None and delta[i] > 0
                and vol_ratio[i] is not None and vol_ratio[i] >= VOL_MIN
                and eur_ret[i] is not None and eur_ret[i] > 0
                and eur_corr[i] is not None and eur_corr[i] > CORR_ON
            )
            if entry:
                in_long = True
        state.append(1 if in_long else 0)
    return computed.select("ts", pl.Series("state_side", state, dtype=pl.Int64))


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

