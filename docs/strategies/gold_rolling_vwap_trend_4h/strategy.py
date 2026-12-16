"""Rules of the gold rolling VWAP trend on 4-hour bars (long-only swing).

`signals(bars)` returns the position wanted after the close of each bar: +1 long, 0 flat.
A close above a rising 40-traded-bar rolling volume-weighted typical price with volume
participation latches a long state until the close falls below the VWAP or its 6-bar slope turns
non-positive; the state is masked to bars whose close timestamp (next bar open) is inside the OTC
CFD session, and flat closed-session bars stay flat.
"""
from __future__ import annotations

import polars as pl

VWAP_WINDOW = 40
SLOPE_LAG = 6
VOL_SHORT = 3
VOL_LONG = 24
VOL_MIN = 1.0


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
    typical = (pl.col("high") + pl.col("low") + pl.col("close")) / 3.0
    pv = (typical * pl.col("volume")).rolling_sum(VWAP_WINDOW)
    vv = pl.col("volume").rolling_sum(VWAP_WINDOW)
    vwap = pl.when(vv > 0).then(pv / vv).otherwise(None)
    mean_long = pl.col("volume").rolling_mean(VOL_LONG)
    computed = traded.with_columns(vwap.alias("vwap_40_4h")).with_columns(
        pl.when(pl.col("vwap_40_4h") > 0)
        .then((pl.col("close") / pl.col("vwap_40_4h") - 1.0) * 100.0)
        .otherwise(None)
        .alias("vwap_dist_40_4h"),
        pl.when(pl.col("vwap_40_4h").shift(SLOPE_LAG) > 0)
        .then((pl.col("vwap_40_4h") / pl.col("vwap_40_4h").shift(SLOPE_LAG) - 1.0) * 100.0)
        .otherwise(None)
        .alias("vwap_slope_6_4h"),
        pl.when(mean_long > 0)
        .then(pl.col("volume").rolling_mean(VOL_SHORT) / mean_long)
        .otherwise(None)
        .alias("vol_ratio_3_24_4h"),
    )
    dist = computed["vwap_dist_40_4h"].to_list()
    slope = computed["vwap_slope_6_4h"].to_list()
    vol_ratio = computed["vol_ratio_3_24_4h"].to_list()
    in_long = False
    state: list[int] = []
    for i in range(computed.height):
        if in_long:
            if (dist[i] is not None and dist[i] < 0) or (slope[i] is not None and slope[i] <= 0):
                in_long = False
        else:
            entry = (
                dist[i] is not None and dist[i] > 0
                and slope[i] is not None and slope[i] > 0
                and vol_ratio[i] is not None and vol_ratio[i] >= VOL_MIN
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
