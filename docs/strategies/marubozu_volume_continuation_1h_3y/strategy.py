"""Rules of marubozu_volume_continuation_1h (see strategy.md). `signals` is causal: row t uses rows <= t."""
import numpy as np
import polars as pl

ATR_PERIOD = 14
RANGE_MIN_ATR = 1.5
CLOSE_POSITION_MIN = 0.85
VOLUME_WINDOW = 24
VOLUME_MIN = 1.5
HOLD_BARS = 12
STOP_ATR = 2.0
TARGET_ATR = 3.0


def _atr() -> pl.Expr:
    previous_close = pl.col("close").shift(1)
    true_range = pl.max_horizontal(
        pl.col("high") - pl.col("low"),
        (pl.col("high") - previous_close).abs(),
        (pl.col("low") - previous_close).abs(),
    )
    return true_range.rolling_mean(ATR_PERIOD)


def _triggers(bars: pl.DataFrame) -> np.ndarray:
    bar_range = pl.col("high") - pl.col("low")
    frame = bars.select(
        (bar_range / _atr().shift(1)).alias("range_atr"),
        ((pl.col("close") - pl.col("low")) / bar_range).alias("position"),
        (pl.col("volume") / pl.col("volume").shift(1).rolling_mean(VOLUME_WINDOW)).alias("expansion"),
    )
    wide, position, expansion = (frame[c].to_numpy() for c in ("range_atr", "position", "expansion"))
    with np.errstate(invalid="ignore"):
        armed = (wide >= RANGE_MIN_ATR) & (expansion >= VOLUME_MIN)
        long_ = armed & (position >= CLOSE_POSITION_MIN)
        short = armed & (position <= 1 - CLOSE_POSITION_MIN)
    return np.where(long_, 1, np.where(short, -1, 0)).astype(np.int8)


def signals(bars: pl.DataFrame) -> pl.DataFrame:
    n = bars.height
    trigger = _triggers(bars)
    atr = bars.select(_atr().alias("atr"))["atr"].to_numpy()
    close, high, low = (bars[c].to_numpy() for c in ("close", "high", "low"))
    side = np.zeros(n, dtype=np.int8)
    cooldown_until = -1
    for t in np.flatnonzero(trigger):
        if t <= cooldown_until:
            continue
        direction = int(trigger[t])
        stop = close[t] - direction * STOP_ATR * atr[t]
        target = close[t] + direction * TARGET_ATR * atr[t]
        cooldown_until = t + HOLD_BARS - 1
        side[t] = direction
        for j in range(t + 1, min(cooldown_until, n - 1) + 1):
            touched = (low[j] <= stop or high[j] >= target) if direction > 0 else (high[j] >= stop or low[j] <= target)
            if touched:
                break
            side[j] = direction
    return pl.DataFrame({"side": side.astype(np.int64)})
