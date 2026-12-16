"""Rules of the gold Ichimoku cloud trend on 4-hour bars (long-only swing).

`signals(bars)` returns the position wanted after the close of each bar: +1 long, 0 flat.
A close above the causal Senkou cloud top with Tenkan-sen above Kijun-sen and volume participation
latches a long state on traded 4h bars until a close falls below Kijun-sen; the state is masked to
bars whose close timestamp (next bar open) is inside the OTC CFD session.
"""
from __future__ import annotations

import polars as pl

TENKAN = 9
KIJUN = 26
SPAN_B = 52
CLOUD_SHIFT = 26
VOL_SHORT = 3
VOL_LONG = 24
VOL_MIN = 1.0


def _midpoint(window: int) -> pl.Expr:
    return (pl.col("high").rolling_max(window) + pl.col("low").rolling_min(window)) / 2.0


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
    computed = traded.with_columns(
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
        pl.when(pl.col("volume").rolling_mean(VOL_LONG) > 0)
        .then(pl.col("volume").rolling_mean(VOL_SHORT) / pl.col("volume").rolling_mean(VOL_LONG))
        .otherwise(None)
        .alias("vol_ratio_3_24_4h"),
    )
    spread = computed["tenkan_kijun_spread_4h"].to_list()
    kumo = computed["kumo_dist_4h"].to_list()
    kijun_dist = computed["price_kijun_dist_4h"].to_list()
    vol_ratio = computed["vol_ratio_3_24_4h"].to_list()
    in_long = False
    state: list[int] = []
    for i in range(computed.height):
        if in_long:
            if kijun_dist[i] is not None and kijun_dist[i] < 0:
                in_long = False
        else:
            entry = (
                spread[i] is not None and spread[i] > 0
                and kumo[i] is not None and kumo[i] > 0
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
