"""Rules of failed_breakout_spring_upthrust_1h (see strategy.md). `signals` is causal: row t uses rows <= t."""
import importlib.util
from pathlib import Path

import numpy as np
import polars as pl

_spec = importlib.util.spec_from_file_location("failed_breakout_features", Path(__file__).with_name("features.py"))
features = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(features)

CLOSE_POSITION_MIN = 0.5
VOLUME_MIN = 1.5
HOLD_BARS = 12
STOP_ATR = 2.0
TARGET_ATR = 3.0


def _triggers(bars: pl.DataFrame) -> np.ndarray:
    prior_low, prior_high = features.prior_extremes()
    frame = bars.select(
        prior_low.alias("prior_low"),
        prior_high.alias("prior_high"),
        features.close_position(bars)["close_position"].alias("position"),
        features.volume_expansion(bars)["volume_ratio_1_24"].alias("expansion"),
    )
    low, high, close = (bars[c].to_numpy() for c in ("low", "high", "close"))
    prior_low_values, prior_high_values, position, expansion = (frame[c].to_numpy() for c in ("prior_low", "prior_high", "position", "expansion"))
    with np.errstate(invalid="ignore"):
        heavy = expansion >= VOLUME_MIN
        spring = heavy & (low < prior_low_values) & (close > prior_low_values) & (position >= CLOSE_POSITION_MIN)
        upthrust = heavy & (high > prior_high_values) & (close < prior_high_values) & (position <= 1 - CLOSE_POSITION_MIN)
    return np.where(spring, 1, np.where(upthrust, -1, 0)).astype(np.int8)


def signals(bars: pl.DataFrame) -> pl.DataFrame:
    n = bars.height
    trigger = _triggers(bars)
    atr = bars.select(features.atr_expr().alias("atr"))["atr"].to_numpy()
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
