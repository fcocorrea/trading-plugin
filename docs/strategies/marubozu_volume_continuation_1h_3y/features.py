"""Feature families of marubozu_volume_continuation_1h (1h bars, ATR(14) in 1h bars).

Every column is causal: row t uses rows <= t only. Names carry the lookback in bars.
"""
import numpy as np  # noqa: F401
import polars as pl

ATR_PERIOD = 14
VOLUME_WINDOW = 24

def _atr() -> pl.Expr:
    previous_close = pl.col("close").shift(1)
    true_range = pl.max_horizontal(
        pl.col("high") - pl.col("low"),
        (pl.col("high") - previous_close).abs(),
        (pl.col("low") - previous_close).abs(),
    )
    return true_range.rolling_mean(ATR_PERIOD)


def candle_shape(bars: pl.DataFrame) -> pl.DataFrame:
    bar_range = pl.col("high") - pl.col("low")
    return bars.select(
        (bar_range / _atr().shift(1)).alias("range_atr"),
        ((pl.col("close") - pl.col("low")) / bar_range).alias("close_position"),
    )


def volume_expansion(bars: pl.DataFrame) -> pl.DataFrame:
    return bars.select((pl.col("volume") / pl.col("volume").shift(1).rolling_mean(VOLUME_WINDOW)).alias("volume_ratio_1_24"))


def candle_sequence(bars: pl.DataFrame) -> pl.DataFrame:
    body = (pl.col("close") - pl.col("open")) / _atr().shift(1)
    return bars.select(body.shift(1).alias("body_prev_1"), body.shift(2).alias("body_prev_2"))
