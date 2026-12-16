"""Rules of the gold Keltner channel breakout trend on 4-hour bars (long-only swing).

`signals(bars)` returns the position wanted after the close of each bar: +1 long, 0 flat.
The Keltner upper-band breakout latches a long state on traded 4h bars until a close falls below
the EMA10 middle line; the state is masked to bars whose close timestamp (next bar open) is inside
the OTC CFD session, and flat closed-session bars stay flat.
"""
from __future__ import annotations

import polars as pl

EMA_SPAN = 10
ATR_PERIOD = 10
BAND_MULT = 1.2
VOL_SHORT = 3
VOL_LONG = 24
VOL_MIN = 1.0


def _true_range() -> pl.Expr:
    previous = pl.col("close").shift(1)
    return pl.max_horizontal(
        pl.col("high") - pl.col("low"),
        (pl.col("high") - previous).abs(),
        (pl.col("low") - previous).abs(),
    )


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
    ema = pl.col("close").ewm_mean(span=EMA_SPAN, adjust=False, min_samples=EMA_SPAN)
    atr = _true_range().rolling_mean(ATR_PERIOD)
    mean_long = pl.col("volume").rolling_mean(VOL_LONG)
    computed = traded.with_columns(ema.alias("ema_10_4h"), atr.alias("atr_10_4h")).with_columns(
        pl.when(pl.col("atr_10_4h") > 0)
        .then((pl.col("close") - (pl.col("ema_10_4h") + BAND_MULT * pl.col("atr_10_4h"))) / pl.col("atr_10_4h"))
        .otherwise(None)
        .alias("keltner_upper_dist_4h"),
        pl.when(pl.col("ema_10_4h") > 0)
        .then(pl.col("close") / pl.col("ema_10_4h") - 1.0)
        .otherwise(None)
        .alias("ema_dist_10_4h"),
        pl.when(mean_long > 0)
        .then(pl.col("volume").rolling_mean(VOL_SHORT) / mean_long)
        .otherwise(None)
        .alias("vol_ratio_3_24_4h"),
    )
    upper_dist = computed["keltner_upper_dist_4h"].to_list()
    ema_dist = computed["ema_dist_10_4h"].to_list()
    vol_ratio = computed["vol_ratio_3_24_4h"].to_list()
    in_long = False
    state: list[int] = []
    for i in range(computed.height):
        breakout = (
            upper_dist[i] is not None and upper_dist[i] > 0
            and vol_ratio[i] is not None and vol_ratio[i] >= VOL_MIN
        )
        if in_long:
            if ema_dist[i] is not None and ema_dist[i] < 0:
                in_long = False
        elif breakout:
            in_long = True
        state.append(1 if in_long else 0)
    return computed.select(
        "ts",
        pl.Series("state_side", state, dtype=pl.Int64),
    )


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
