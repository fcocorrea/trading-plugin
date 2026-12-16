"""Feature families of intraday_momentum_us_session_1h (ETHUSDT 1h decision bars, 1d views from the same bars).

Every column is causal: the 1d forming bar aggregates the 1h bars of the UTC day up to row t, and the closed-day
indicators use complete days only (`trading_engine.mtf`). Names carry the timeframe as a prefix.
"""
import polars as pl
from trading_engine import mtf

BASE = "1h"
DAY = "1d"
BARS_PER_DAY = 24
DAILY_ATR_PERIOD = 14
DAILY_VOLUME_WINDOW = 20


def _daily_indicators(days: pl.DataFrame) -> pl.DataFrame:
    previous_close = pl.col("close").shift(1)
    true_range = pl.max_horizontal(
        pl.col("high") - pl.col("low"),
        (pl.col("high") - previous_close).abs(),
        (pl.col("low") - previous_close).abs(),
    )
    return days.select(
        (true_range.rolling_mean(DAILY_ATR_PERIOD) / pl.col("close")).alias("atr_fraction_14"),
        pl.col("volume").rolling_mean(DAILY_VOLUME_WINDOW).alias("volume_mean_20"),
    )


def _views(bars: pl.DataFrame) -> pl.DataFrame:
    forming = mtf.forming_bars(bars, BASE, DAY)
    closed = mtf.on_closed(bars, BASE, DAY, _daily_indicators)
    return pl.concat([forming, closed], how="horizontal")


def day_move(bars: pl.DataFrame) -> pl.DataFrame:
    return _views(bars).select(
        ((pl.col("1d_close") / pl.col("1d_open") - 1) / pl.col("1d_atr_fraction_14")).alias("1d_ret_so_far_atr")
    ).fill_nan(None)


def day_position(bars: pl.DataFrame) -> pl.DataFrame:
    return _views(bars).select(
        ((pl.col("1d_close") - pl.col("1d_low")) / (pl.col("1d_high") - pl.col("1d_low"))).alias("1d_close_position_so_far")
    ).fill_nan(None)


def day_volume(bars: pl.DataFrame) -> pl.DataFrame:
    pro_rated = pl.col("1d_volume_mean_20") * pl.col("1d_bars_in_bucket") / BARS_PER_DAY
    return _views(bars).select((pl.col("1d_volume") / pro_rated).alias("1d_volume_so_far_ratio_20")).fill_nan(None)


def bars_into_day(bars: pl.DataFrame) -> pl.Series:
    return mtf.forming_bars(bars, BASE, DAY)["1d_bars_in_bucket"]
