"""Rules of intraday_momentum_us_session_1h (see strategy.md). `signals` is causal: row t uses rows <= t."""
import importlib.util
from pathlib import Path

import numpy as np
import polars as pl

_spec = importlib.util.spec_from_file_location("intraday_momentum_features", Path(__file__).with_name("features.py"))
features = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(features)

DECISION_BAR_OF_DAY = 14
DAY_MOVE_MIN = 0.5
POSITION_EXTREME = 0.7
VOLUME_MIN = 1.0
HOLD_BARS = 10
ATR_PERIOD = 14
STOP_ATR = 2.0
TARGET_ATR = 3.0


def _triggers(bars: pl.DataFrame) -> np.ndarray:
    move = features.day_move(bars)["1d_ret_so_far_atr"].to_numpy()
    position = features.day_position(bars)["1d_close_position_so_far"].to_numpy()
    volume = features.day_volume(bars)["1d_volume_so_far_ratio_20"].to_numpy()
    at_decision_hour = features.bars_into_day(bars).to_numpy() == DECISION_BAR_OF_DAY
    with np.errstate(invalid="ignore"):
        eligible = at_decision_hour & (volume >= VOLUME_MIN)
        long = eligible & (move >= DAY_MOVE_MIN) & (position >= POSITION_EXTREME)
        short = eligible & (move <= -DAY_MOVE_MIN) & (position <= 1 - POSITION_EXTREME)
    return np.where(long, 1, np.where(short, -1, 0)).astype(np.int8)


def _atr(bars: pl.DataFrame) -> np.ndarray:
    previous_close = pl.col("close").shift(1)
    true_range = pl.max_horizontal(
        pl.col("high") - pl.col("low"),
        (pl.col("high") - previous_close).abs(),
        (pl.col("low") - previous_close).abs(),
    )
    return bars.select(true_range.rolling_mean(ATR_PERIOD).alias("atr"))["atr"].to_numpy()


def signals(bars: pl.DataFrame) -> pl.DataFrame:
    n = bars.height
    trigger = _triggers(bars)
    atr = _atr(bars)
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
