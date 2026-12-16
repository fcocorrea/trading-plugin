"""Tests of the rules in strategy.py and the causes of the feature families.

Run with the engine's interpreter and PYTHONPATH pointing at the plugin engine:
    python -m pytest experiments/gold_keltner_breakout_trend_4h -q
"""
from __future__ import annotations

import importlib.util
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import polars as pl

HERE = Path(__file__).resolve().parent


def _load(filename: str):
    spec = importlib.util.spec_from_file_location(f"exp_{HERE.name}_{Path(filename).stem}", HERE / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


strategy = _load("strategy.py")
features = _load("features.py")


def _bars(closes, volumes=None, start=datetime(2026, 1, 5, tzinfo=timezone.utc)) -> pl.DataFrame:
    n = len(closes)
    if volumes is None:
        volumes = [10.0] * n
    close = pl.Series(closes, dtype=pl.Float64)
    volume = pl.Series(volumes, dtype=pl.Float64)
    return pl.DataFrame({
        "symbol": ["XAUUSDc"] * n,
        "ts": [start + timedelta(hours=4 * i) for i in range(n)],
        "open": close,
        "high": close + 1.0,
        "low": close - 1.0,
        "close": close,
        "vwap": close,
        "volume": volume,
        "quote_volume": [None] * n,
        "buy_volume": [0.0] * n,
        "sell_volume": [0.0] * n,
        "n_trades": [0] * n,
    })


def _breakout_series(n: int = 120, start: float = 2000.0) -> pl.DataFrame:
    i = np.arange(n, dtype=float)
    closes = start + 0.6 * i + 6.0 * np.sin(i * 0.5)
    return _bars(list(closes))


def _same(left: pl.Series, right: pl.Series) -> bool:
    a = left.cast(pl.Float64).to_numpy().astype(float)
    b = right.cast(pl.Float64).to_numpy().astype(float)
    return bool(np.allclose(a, b, rtol=0, atol=1e-9, equal_nan=True))


def test_contract_holds():
    out = strategy.signals(_breakout_series())
    assert out.height == 120
    assert out["side"].dtype.is_integer()
    assert set(out["side"].unique().to_list()) <= {0, 1}


def test_breakout_series_produces_long_signals():
    out = strategy.signals(_breakout_series())
    assert (out["side"] == 1).any()


def test_flat_market_stays_flat():
    bars = _bars([2000.0] * 120)
    assert strategy.signals(bars)["side"].to_list() == [0] * 120


def test_downtrend_has_no_long_signals():
    bars = _bars(list(2000.0 - 1.0 * np.arange(120, dtype=float)))
    assert strategy.signals(bars)["side"].to_list() == [0] * 120


def test_zero_volume_bars_get_no_side():
    bars = _breakout_series().with_columns(pl.lit(0.0).alias("volume"))
    assert strategy.signals(bars)["side"].to_list() == [0] * 120


def test_execution_mask_boundaries():
    stamps = pl.DataFrame({
        "ts": [
            datetime(2026, 1, 3, 0, 0, tzinfo=timezone.utc),   # Saturday: closed
            datetime(2026, 1, 4, 20, 0, tzinfo=timezone.utc),  # Sunday before 22:00: closed
            datetime(2026, 1, 5, 0, 0, tzinfo=timezone.utc),   # Monday 00:00: open
            datetime(2026, 1, 5, 21, 0, tzinfo=timezone.utc),  # daily break: closed
            datetime(2026, 1, 9, 20, 0, tzinfo=timezone.utc),  # Friday before close: open
            datetime(2026, 1, 9, 21, 0, tzinfo=timezone.utc),  # Friday close: closed
        ]
    })
    got = stamps.select(strategy._executable(pl.col("ts")).alias("ok"))["ok"].to_list()
    assert got == [False, False, True, False, True, False]


def test_no_look_ahead():
    bars = _breakout_series()
    full = strategy.signals(bars)["side"].to_list()
    for cut in (40, 70, 95, 115):
        assert strategy.signals(bars.head(cut))["side"].to_list() == full[:cut]


def test_features_are_causal():
    bars = _breakout_series()
    for fn in (features.keltner_breakout, features.volume_participation):
        full = fn(bars)
        for cut in (30, 70, 100):
            truncated = fn(bars.head(cut))
            for column in full.columns:
                if column == "ts":
                    continue
                assert _same(full[column].head(cut), truncated[column]), (fn.__name__, column, cut)


def test_indicators_agree_with_the_declared_features():
    bars = _breakout_series()
    states = strategy._state_table(bars)
    kelt = features.keltner_breakout(bars)
    vol = features.volume_participation(bars)
    state_by_ts = dict(zip(states["ts"].to_list(), states["state_side"].to_list()))
    in_long = False
    for i, ts in enumerate(bars["ts"].to_list()):
        upper = kelt["keltner_upper_dist_4h"][i]
        ema_dist = kelt["ema_dist_10_4h"][i]
        vol_ratio = vol["vol_ratio_3_24_4h"][i]
        breakout = upper is not None and upper > 0 and vol_ratio is not None and vol_ratio >= 1.0
        if in_long:
            if ema_dist is not None and ema_dist < 0:
                in_long = False
        elif breakout:
            in_long = True
        assert state_by_ts[ts] == (1 if in_long else 0)
    assert any(v == 1 for v in state_by_ts.values())
