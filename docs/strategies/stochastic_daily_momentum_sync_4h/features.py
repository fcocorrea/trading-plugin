"""Feature families of this experiment (ML4T ch08).

One function per family in setup.yaml, same name. Bars of ONE symbol sorted by ts; same rows back;
causal windows only. The daily stochastic uses the last closed 1d bar through `trading_engine.mtf`.
"""
import polars as pl

from trading_engine import mtf

BASE = "4h"
HIGHER = "1d"
STOCH_PERIOD = 14
SMOOTH_K = 3
SMOOTH_D = 3


def _stochastic(period: int = STOCH_PERIOD, smooth_k: int = SMOOTH_K, smooth_d: int = SMOOTH_D):
    lowest = pl.col("low").rolling_min(period)
    highest = pl.col("high").rolling_max(period)
    span = highest - lowest
    raw_k = pl.when(span > 0).then((pl.col("close") - lowest) / span * 100.0).otherwise(50.0)
    k = raw_k.rolling_mean(smooth_k)
    d = k.rolling_mean(smooth_d)
    return k, d


def daily_stochastic(bars: pl.DataFrame) -> pl.DataFrame:
    """Closed daily slow stochastic %K, %D and their difference."""
    def indicator(series: pl.DataFrame) -> pl.DataFrame:
        k, d = _stochastic()
        return series.select(
            k.alias("k_1d"),
            d.alias("d_1d"),
            (k - d).alias("k_minus_d_1d"),
        )

    return mtf.on_closed(bars, BASE, HIGHER, indicator, prefix="")


def intraday_stochastic(bars: pl.DataFrame) -> pl.DataFrame:
    """4h slow stochastic and volume participation."""
    k, d = _stochastic()
    mean_volume = pl.col("volume").rolling_mean(24)
    return bars.select(
        k.alias("k_4h"),
        d.alias("d_4h"),
        (k - d).alias("k_minus_d_4h"),
        pl.when(mean_volume > 0).then(pl.col("volume") / mean_volume).otherwise(None).alias("rel_volume_24_4h"),
        pl.when(mean_volume > 0).then(pl.col("volume").rolling_mean(3) / mean_volume).otherwise(None).alias("volume_trend_3_4h"),
    )
