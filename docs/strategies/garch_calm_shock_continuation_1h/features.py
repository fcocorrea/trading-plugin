"""Feature families of garch_calm_shock_continuation_1h (1h bars).

GARCH(1,1) on hourly log returns in basis points:  sigma2[t] = omega + alpha * r[t-1]^2 + beta * sigma2[t-1].
The parameters are the Gaussian maximum-likelihood fit on BTCUSDT 1h bars from 2023-10-01 to 2024-05-08, the data that
precedes the first validation window of every fold; they are frozen here and the recursion only runs forward, so
sigma2[t] is the forecast made at the close of bar t-1 for the return of bar t and row t uses rows <= t only.
The recursion starts at the unconditional variance, never at a sample statistic.
"""
import numpy as np
import polars as pl

OMEGA = 196.665707
ALPHA = 0.189950
BETA = 0.766157
CALM_WINDOW = 168
VOLUME_WINDOW = 24


def garch_variance(close: np.ndarray) -> np.ndarray:
    """One-step variance forecast aligned to each bar's own return (NaN for the first bar)."""
    returns_bps = np.concatenate([[np.nan], np.diff(np.log(close)) * 1e4])
    variance = np.empty(len(close))
    variance[0] = OMEGA / (1.0 - ALPHA - BETA)
    for t in range(1, len(close)):
        previous_return = 0.0 if np.isnan(returns_bps[t - 1]) else returns_bps[t - 1]
        variance[t] = OMEGA + ALPHA * previous_return ** 2 + BETA * variance[t - 1]
    return variance


def garch_state(bars: pl.DataFrame) -> pl.DataFrame:
    close = bars["close"].to_numpy()
    variance = garch_variance(close)
    sigma = pl.Series("sigma_bps", np.sqrt(variance))
    returns_bps = pl.Series("r", np.concatenate([[np.nan], np.diff(np.log(close)) * 1e4])).fill_nan(None)
    median = sigma.rolling_median(CALM_WINDOW)
    return pl.DataFrame({
        "garch_z": returns_bps / sigma,
        "garch_sigma_bps": sigma,
        "garch_sigma_ratio_168": sigma / median,
    })


def volume_expansion(bars: pl.DataFrame) -> pl.DataFrame:
    return bars.select((pl.col("volume") / pl.col("volume").shift(1).rolling_mean(VOLUME_WINDOW)).alias("volume_ratio_1_24"))


def atr_expr() -> pl.Expr:
    previous_close = pl.col("close").shift(1)
    true_range = pl.max_horizontal(
        pl.col("high") - pl.col("low"),
        (pl.col("high") - previous_close).abs(),
        (pl.col("low") - previous_close).abs(),
    )
    return true_range.rolling_mean(14)
