"""Rules of the gold Bollinger channel rebound reversion on 4-hour bars (long-only event).

`signals(bars)` returns the position wanted after the close of each bar: +1 long, 0 flat.
A rebound trigger in the lower part of the Bollinger channel opens a fixed 6-traded-bar long event
(non-overlapping); the side is written only on traded bars whose close timestamp (next bar open) is
inside the OTC CFD session.
"""
from __future__ import annotations

import numpy as np
import polars as pl

BB_WINDOW = 20
BB_K = 2.0
VOL_SHORT = 3
VOL_LONG = 24
PCTB_MIN = 0.1
PCTB_MAX = 0.35
VOL_MAX = 1.2
HOLD_BARS = 6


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
    """Long event side on the timestamp grid of the received bars."""
    side = np.zeros(bars.height, dtype=np.int64)
    if bars.height == 0:
        return bars.select("ts", pl.Series("side_state", side, dtype=pl.Int64))
    marked = bars.with_row_index("row").with_columns(_executable(pl.col("ts")).alias("exec"))
    traded = marked.filter(pl.col("volume") > 0).sort("ts")
    computed = traded.with_columns(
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
        (pl.col("pctb_20_4h") - pl.col("pctb_20_4h").shift(1)).alias("pctb_delta_1_4h"),
    ).with_columns(
        pl.when(pl.col("volume").rolling_mean(VOL_LONG) > 0)
        .then(pl.col("volume").rolling_mean(VOL_SHORT) / pl.col("volume").rolling_mean(VOL_LONG))
        .otherwise(None)
        .alias("vol_ratio_3_24_4h"),
    )
    rows = computed["row"].to_list()
    execu = computed["exec"].to_list()
    pctb = computed["pctb_20_4h"].to_list()
    delta = computed["pctb_delta_1_4h"].to_list()
    vol_ratio = computed["vol_ratio_3_24_4h"].to_list()
    i = 0
    m = computed.height
    while i < m:
        entry = (
            execu[i]
            and pctb[i] is not None and PCTB_MIN < pctb[i] < PCTB_MAX
            and delta[i] is not None and delta[i] > 0
            and vol_ratio[i] is not None and vol_ratio[i] <= VOL_MAX
        )
        if entry:
            held = 0
            j = i
            while j < m and held < HOLD_BARS:
                if execu[j]:
                    side[rows[j]] = 1
                    held += 1
                j += 1
            i = j
        else:
            i += 1
    return bars.select("ts", pl.Series("side_state", side, dtype=pl.Int64))


def signals(bars: pl.DataFrame) -> pl.DataFrame:
    if bars.height == 0:
        return pl.DataFrame({"side": pl.Series([], dtype=pl.Int64)})
    out = _state_table(bars).select(pl.col("side_state").alias("side"))
    return out
