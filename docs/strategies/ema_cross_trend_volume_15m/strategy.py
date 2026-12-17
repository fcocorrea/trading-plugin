"""Rules of ema_cross_trend_volume_15m (see strategy.md). `signals` is causal: row t uses rows <= t."""
import importlib.util
from pathlib import Path

import numpy as np
import polars as pl

_spec = importlib.util.spec_from_file_location("ema_cross_features", Path(__file__).with_name("features.py"))
features = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(features)

VOLUME_RATIO_MIN = 1.0
# Mirrors of risk_profile.yaml (structural stop, 2026-12-17), used only to stop holding the side after the
# engine's own barriers: the engine places the real stop and target.
BUFFER_ATR = 0.25
REWARD_RISK = 2.0
BREAK_EVEN_TRIGGER_R = 1.0
BREAK_EVEN_BUFFER_ATR = 0.1


def triggers(view: pl.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    """Side wanted at each bar and its invalidation level: long when the 9-bar EMA of the cash closes crosses above the
    21-bar EMA while the 80-bar EMA is rising and the bar's tick volume is above the mean of the previous 20 cash bars;
    the invalidation is the lowest low of the last 5 cash bars, the swing the cross came from. Short mirrors it. One
    entry a day, decided between 10:00 and 14:45 New York."""
    window = pl.col("is_cash") & pl.col("open_minute").is_between(features.FIRST_ENTRY_OPEN, features.LAST_ENTRY_OPEN)
    heavy = pl.col("volume") > VOLUME_RATIO_MIN * pl.col("volume_mean")
    up = (window & (features.spread() > 0) & (pl.col("previous_spread") <= 0) & (pl.col("trend_change") > 0) & heavy
          & (pl.col("close") > pl.col("swing_low")))
    down = (window & (features.spread() < 0) & (pl.col("previous_spread") >= 0) & (pl.col("trend_change") < 0) & heavy
            & (pl.col("close") < pl.col("swing_high")))
    frame = view.select(
        pl.when(up.fill_null(False)).then(1).when(down.fill_null(False)).then(-1).otherwise(0).cast(pl.Int8).alias("side"),
        pl.when(up.fill_null(False)).then(pl.col("swing_low")).otherwise(pl.col("swing_high")).alias("level"),
    )
    side = frame["side"].to_numpy().copy()
    days = view["day"].to_numpy()
    traded = set()
    for t in np.flatnonzero(side):
        if days[t] in traded:
            side[t] = 0
        else:
            traded.add(days[t])
    return side, frame["level"].fill_null(float("nan")).to_numpy()


def signals(bars: pl.DataFrame) -> pl.DataFrame:
    view = features.session_view(bars)
    trigger, levels = triggers(view)
    atr = view["atr"].fill_null(float("nan")).to_numpy()
    minute = view["open_minute"].to_numpy()
    days = view["day"].to_numpy()
    close, high, low = (bars[c].to_numpy() for c in ("close", "high", "low"))
    n = bars.height
    side = np.zeros(n, dtype=np.int8)
    invalidation = np.full(n, np.nan)
    for t in np.flatnonzero(trigger):
        direction = int(trigger[t])
        level = float(levels[t])
        entry = close[t]
        stop = level - direction * BUFFER_ATR * atr[t]
        risk = direction * (entry - stop)
        target = entry + direction * REWARD_RISK * risk
        break_even_trigger = entry + direction * BREAK_EVEN_TRIGGER_R * risk
        break_even_stop = entry + direction * BREAK_EVEN_BUFFER_ATR * atr[t]
        side[t] = direction
        invalidation[t] = level
        j = t + 1
        while j < n and days[j] == days[t] and minute[j] <= features.LAST_HOLD_OPEN:
            if direction > 0:
                touched = low[j] <= stop or high[j] >= target
                reached = high[j] >= break_even_trigger
            else:
                touched = high[j] >= stop or low[j] <= target
                reached = low[j] <= break_even_trigger
            if touched:
                break
            side[j] = direction
            invalidation[j] = level
            if reached:
                stop = break_even_stop
            j += 1
    return pl.DataFrame({"side": side.astype(np.int64), "invalidation": invalidation})
