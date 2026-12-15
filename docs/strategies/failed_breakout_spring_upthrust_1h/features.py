"""Feature families of failed_breakout_spring_upthrust_1h (1h bars, ATR(14) in 1h bars).

Every column is causal: row t uses rows <= t only (the reference extremes are those of the 48 bars before t).
Names carry the lookback in bars.
"""
import polars as pl

ATR_PERIOD = 14
EXTREME_WINDOW = 48
VOLUME_WINDOW = 24


def atr_expr() -> pl.Expr:
    previous_close = pl.col("close").shift(1)
    true_range = pl.max_horizontal(
        pl.col("high") - pl.col("low"),
        (pl.col("high") - previous_close).abs(),
        (pl.col("low") - previous_close).abs(),
    )
    return true_range.rolling_mean(ATR_PERIOD)


def prior_extremes() -> tuple[pl.Expr, pl.Expr]:
    return pl.col("low").shift(1).rolling_min(EXTREME_WINDOW), pl.col("high").shift(1).rolling_max(EXTREME_WINDOW)


def pierce_and_recovery(bars: pl.DataFrame) -> pl.DataFrame:
    prior_low, prior_high = prior_extremes()
    atr = atr_expr().shift(1)
    return bars.select(
        ((prior_low - pl.col("low")) / atr).alias("pierce_below_48_atr"),
        ((pl.col("high") - prior_high) / atr).alias("pierce_above_48_atr"),
        ((pl.col("close") - prior_low) / atr).alias("close_over_prior_low_atr"),
        ((prior_high - pl.col("close")) / atr).alias("close_under_prior_high_atr"),
    )


def close_position(bars: pl.DataFrame) -> pl.DataFrame:
    bar_range = pl.col("high") - pl.col("low")
    return bars.select(((pl.col("close") - pl.col("low")) / bar_range).alias("close_position"))


def volume_expansion(bars: pl.DataFrame) -> pl.DataFrame:
    return bars.select((pl.col("volume") / pl.col("volume").shift(1).rolling_mean(VOLUME_WINDOW)).alias("volume_ratio_1_24"))
