"""Rules of bos_fvg_retrace_15m (see strategy.md). `signals` is causal: row t uses rows <= t."""
import importlib.util
from pathlib import Path

import numpy as np
import polars as pl

_spec = importlib.util.spec_from_file_location("bos_fvg_retrace_features", Path(__file__).with_name("features.py"))
features = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(features)


def triggers(view: pl.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    """First retrace into an active BOS fair value gap each day, and its invalidation: the extreme of the bar that
    launched the displacement."""
    s = features.setups(view)
    side = features.one_entry_a_day(s["trigger"], view["day"].to_numpy())
    return side, np.where(side != 0, s["level"], np.nan)


def signals(bars: pl.DataFrame) -> pl.DataFrame:
    view = features.session_view(bars)
    side, level = triggers(view)
    return features.hold_until_barriers(side, level, view)
