"""Tests of the rules in strategy.py and the causes of the feature families.

Run with the engine's interpreter and PYTHONPATH pointing at the plugin engine:
    python -m pytest experiments/stochastic_daily_momentum_sync_4h -q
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


def _bars(closes, volumes=None) -> pl.DataFrame:
    n = len(closes)
    if volumes is None:
        volumes = [10.0] * n
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    close = pl.Series(closes, dtype=pl.Float64)
    volume = pl.Series(volumes, dtype=pl.Float64)
    return pl.DataFrame({
        "symbol": ["LINKUSDT"] * n,
        "ts": [start + timedelta(hours=4 * i) for i in range(n)],
        "open": close,
        "high": close + 0.2,
        "low": close - 0.2,
        "close": close,
        "vwap": close,
        "volume": volume,
        "quote_volume": volume * close,
        "buy_volume": volume * 0.5,
        "sell_volume": volume * 0.5,
        "n_trades": [10] * n,
    })


def _wavy(step: float, n: int = 420, start: float = 100.0) -> pl.DataFrame:
    i = np.arange(n, dtype=float)
    closes = start + step * i + 0.8 * np.sin(i * 0.55)
    return _bars(list(closes))


def _same(left: pl.Series, right: pl.Series) -> bool:
    a = left.cast(pl.Float64).to_numpy().astype(float)
    b = right.cast(pl.Float64).to_numpy().astype(float)
    return bool(np.allclose(a, b, rtol=0, atol=1e-9, equal_nan=True))


def test_contract_holds():
    out = strategy.signals(_wavy(0.05))
    assert out.height == 420
    assert out["side"].dtype.is_integer()
    assert set(out["side"].unique().to_list()) <= {-1, 0, 1}


def test_wavy_uptrend_produces_long_signals():
    out = strategy.signals(_wavy(0.05))
    assert (out["side"] == 1).any()


def test_wavy_downtrend_produces_short_signals():
    out = strategy.signals(_wavy(-0.05))
    assert (out["side"] == -1).any()


def test_flat_market_stays_flat():
    bars = _bars([100.0] * 420)
    assert strategy.signals(bars)["side"].to_list() == [0] * 420


def test_no_look_ahead():
    bars = _wavy(0.05)
    full = strategy.signals(bars)["side"].to_list()
    for cut in (130, 220, 330, 399):
        assert strategy.signals(bars.head(cut))["side"].to_list() == full[:cut]


def test_features_are_causal():
    bars = _wavy(0.05)
    for fn in (features.daily_stochastic, features.intraday_stochastic):
        full = fn(bars)
        for cut in (220, 330, 399):
            truncated = fn(bars.head(cut))
            for column in full.columns:
                assert _same(full[column].head(cut), truncated[column]), (fn.__name__, column, cut)


def test_indicators_agree_with_the_declared_features():
    bars = _wavy(0.05)
    ind = strategy._indicators(bars)
    daily = features.daily_stochastic(bars)
    intraday = features.intraday_stochastic(bars)
    pairs = [
        (ind["k_1d"], daily["k_1d"]),
        (ind["k_minus_d_1d"], daily["k_minus_d_1d"]),
        (ind["k_4h"], intraday["k_4h"]),
        (ind["k_minus_d_4h"], intraday["k_minus_d_4h"]),
        (ind["volume_trend_3_4h"], intraday["volume_trend_3_4h"]),
    ]
    for left, right in pairs:
        assert _same(left, right)
