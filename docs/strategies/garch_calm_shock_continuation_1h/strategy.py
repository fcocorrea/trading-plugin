"""Rules of garch_calm_shock_continuation_1h (see strategy.md). `signals` is causal: row t uses rows <= t."""
import importlib.util
from pathlib import Path

import numpy as np
import polars as pl

_spec = importlib.util.spec_from_file_location("garch_features", Path(__file__).with_name("features.py"))
features = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(features)

SHOCK_Z_MIN = 3.0
CALM_RATIO_MAX = 1.0
VOLUME_MIN = 1.5
HOLD_BARS = 12
STOP_ATR = 2.0
TARGET_ATR = 3.0


def _triggers(bars: pl.DataFrame) -> np.ndarray:
    state = features.garch_state(bars)
    z = state["garch_z"].to_numpy()
    calm = state["garch_sigma_ratio_168"].to_numpy()
    expansion = features.volume_expansion(bars)["volume_ratio_1_24"].to_numpy()
    with np.errstate(invalid="ignore"):
        armed = (calm <= CALM_RATIO_MAX) & (expansion >= VOLUME_MIN)
        long_ = armed & (z >= SHOCK_Z_MIN)
        short = armed & (z <= -SHOCK_Z_MIN)
    return np.where(long_, 1, np.where(short, -1, 0)).astype(np.int8)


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
