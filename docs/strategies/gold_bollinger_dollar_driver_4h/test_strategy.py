"""Tests of the rules in strategy.py and the causes of the feature families.

Run with the engine's interpreter and PYTHONPATH pointing at the plugin engine:
    python -m pytest experiments/gold_bollinger_dollar_driver_4h -q
The reference EURUSDc series is synthetic in these tests: _load_reference is monkeypatched so the
rules and the causality of the correlation columns are checked without touching workspace data.
"""
from __future__ import annotations

import importlib.util
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import polars as pl
import pytest

HERE = Path(__file__).resolve().parent


def _load(filename: str):
    spec = importlib.util.spec_from_file_location(f"exp_{HERE.name}_{Path(filename).stem}", HERE / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


strategy = _load("strategy.py")
features = _load("features.py")

START = datetime(2026, 1, 5, tzinfo=timezone.utc)


def _gold_bars(closes, volumes=None, start=START) -> pl.DataFrame:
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


def _eur_bars(n: int, start=START) -> pl.DataFrame:
    # deterministic series positively correlated with the synthetic gold wave (phase aligned to START)
    stamps = [start + timedelta(hours=4 * i) for i in range(n)]
    idx = np.arange(n, dtype=float)
    phase = np.array([(t - START).total_seconds() / (4 * 3600) for t in stamps])
    eclose = 1.1 + 0.0008 * idx + 0.004 * np.sin(phase * 0.5)
    close = pl.Series(eclose, dtype=pl.Float64)
    return pl.DataFrame({
        "symbol": ["EURUSDc"] * n,
        "ts": stamps,
        "open": close,
        "high": close + 0.001,
        "low": close - 0.001,
        "close": close,
        "volume": pl.Series([50.0] * n, dtype=pl.Float64),
    })


def _eur_loader(n_ref: int):
    ref = _eur_bars(400, start=START - timedelta(days=20))

    def loader(first_ts, last_ts):
        return ref.filter((pl.col("ts") >= first_ts - timedelta(hours=4)) & (pl.col("ts") <= last_ts)).sort("ts")

    return loader


def _wave_up(n: int = 120, start: float = 2000.0) -> pl.DataFrame:
    i = np.arange(n, dtype=float)
    closes = start + 1.0 * i + 6.0 * np.sin(i * 0.5)
    return _gold_bars(list(closes))


def _same(left: pl.Series, right: pl.Series) -> bool:
    a = left.cast(pl.Float64).to_numpy().astype(float)
    b = right.cast(pl.Float64).to_numpy().astype(float)
    return bool(np.allclose(a, b, rtol=0, atol=1e-9, equal_nan=True))


@pytest.fixture(autouse=True)
def synthetic_reference(monkeypatch):
    loader = _eur_loader(140)
    monkeypatch.setattr(features, "_load_reference", loader)
    monkeypatch.setattr(strategy, "_load_reference", loader)


def test_contract_holds():
    out = strategy.signals(_wave_up())
    assert out.height == 120
    assert out["side"].dtype.is_integer()
    assert set(out["side"].unique().to_list()) <= {0, 1}


def test_uptrend_produces_long_signals():
    out = strategy.signals(_wave_up())
    assert (out["side"] == 1).any()


def test_flat_market_stays_flat():
    bars = _gold_bars([2000.0] * 120)
    assert strategy.signals(bars)["side"].to_list() == [0] * 120


def test_downtrend_has_no_long_signals():
    bars = _gold_bars(list(2000.0 - 1.0 * np.arange(120, dtype=float)))
    assert strategy.signals(bars)["side"].to_list() == [0] * 120


def test_zero_volume_bars_get_no_side():
    bars = _wave_up().with_columns(pl.lit(0.0).alias("volume"))
    assert strategy.signals(bars)["side"].to_list() == [0] * 120


def test_execution_mask_boundaries():
    stamps = pl.DataFrame({
        "ts": [
            datetime(2026, 1, 3, 0, 0, tzinfo=timezone.utc),
            datetime(2026, 1, 4, 20, 0, tzinfo=timezone.utc),
            datetime(2026, 1, 5, 0, 0, tzinfo=timezone.utc),
            datetime(2026, 1, 5, 21, 0, tzinfo=timezone.utc),
            datetime(2026, 1, 9, 20, 0, tzinfo=timezone.utc),
            datetime(2026, 1, 9, 21, 0, tzinfo=timezone.utc),
        ]
    })
    got = stamps.select(strategy._executable(pl.col("ts")).alias("ok"))["ok"].to_list()
    assert got == [False, False, True, False, True, False]


def test_no_look_ahead():
    bars = _wave_up()
    full = strategy.signals(bars)["side"].to_list()
    for cut in (50, 75, 100, 115):
        assert strategy.signals(bars.head(cut))["side"].to_list() == full[:cut]


def test_features_are_causal_including_correlation_columns():
    bars = _wave_up()
    for fn in (features.bollinger_trend, features.volume_participation, features.dollar_driver):
        full = fn(bars)
        for cut in (50, 80, 105):
            truncated = fn(bars.head(cut))
            for column in full.columns:
                if column == "ts":
                    continue
                assert _same(full[column].head(cut), truncated[column]), (fn.__name__, column, cut)


def test_indicators_agree_with_the_declared_features():
    bars = _wave_up()
    states = strategy._state_table(bars)
    bb = features.bollinger_trend(bars)
    vol = features.volume_participation(bars)
    drv = features.dollar_driver(bars)
    state_by_ts = dict(zip(states["ts"].to_list(), states["state_side"].to_list()))
    in_long = False
    for i, ts in enumerate(bars["ts"].to_list()):
        pctb = bb["pctb_20_4h"][i]
        delta = bb["pctb_delta_3_4h"][i]
        vr = vol["vol_ratio_3_24_4h"][i]
        eur_ret = drv["eurusd_ret_6_4h"][i]
        corr = drv["eurusd_corr_60_4h"][i]
        if in_long:
            if (pctb is not None and pctb < 0.5) or (corr is not None and corr < 0.0):
                in_long = False
        else:
            entry = (pctb is not None and pctb > 0.7 and delta is not None and delta > 0
                     and vr is not None and vr >= 1.0 and eur_ret is not None and eur_ret > 0
                     and corr is not None and corr > 0.2)
            if entry:
                in_long = True
        assert state_by_ts[ts] == (1 if in_long else 0)
    assert any(v == 1 for v in state_by_ts.values())
