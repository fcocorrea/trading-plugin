"""Tests of the rules in strategy.py and the causes of the feature families.

Run with the engine's interpreter and PYTHONPATH pointing at the plugin engine:
    python -m pytest experiments/gold_ichimoku_cloud_trend_4h -q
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


def _wave_up(n: int = 180, start: float = 2000.0) -> pl.DataFrame:
    i = np.arange(n, dtype=float)
    closes = start + 1.0 * i + 8.0 * np.sin(i * 0.45)
    return _bars(list(closes))


def _same(left: pl.Series, right: pl.Series) -> bool:
    a = left.cast(pl.Float64).to_numpy().astype(float)
    b = right.cast(pl.Float64).to_numpy().astype(float)
    return bool(np.allclose(a, b, rtol=0, atol=1e-9, equal_nan=True))


def test_contract_holds():
    out = strategy.signals(_wave_up())
    assert out.height == 180
    assert out["side"].dtype.is_integer()
    assert set(out["side"].unique().to_list()) <= {0, 1}


def test_uptrend_produces_long_signals():
    out = strategy.signals(_wave_up())
    assert (out["side"] == 1).any()


def test_flat_market_stays_flat():
    bars = _bars([2000.0] * 180)
    assert strategy.signals(bars)["side"].to_list() == [0] * 180


def test_downtrend_has_no_long_signals():
    bars = _bars(list(2000.0 - 1.0 * np.arange(180, dtype=float)))
    assert strategy.signals(bars)["side"].to_list() == [0] * 180


def test_zero_volume_bars_get_no_side():
    bars = _wave_up().with_columns(pl.lit(0.0).alias("volume"))
    assert strategy.signals(bars)["side"].to_list() == [0] * 180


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
    for cut in (70, 110, 150, 170):
        assert strategy.signals(bars.head(cut))["side"].to_list() == full[:cut]


def test_features_are_causal():
    bars = _wave_up()
    for fn in (features.ichimoku_trend, features.volume_participation):
        full = fn(bars)
        for cut in (80, 120, 160):
            truncated = fn(bars.head(cut))
            for column in full.columns:
                if column == "ts":
                    continue
                assert _same(full[column].head(cut), truncated[column]), (fn.__name__, column, cut)


def test_indicators_agree_with_the_declared_features():
    bars = _wave_up()
    states = strategy._state_table(bars)
    ichi = features.ichimoku_trend(bars)
    vol = features.volume_participation(bars)
    state_by_ts = dict(zip(states["ts"].to_list(), states["state_side"].to_list()))
    in_long = False
    for i, ts in enumerate(bars["ts"].to_list()):
        spread = ichi["tenkan_kijun_spread_4h"][i]
        kumo = ichi["kumo_dist_4h"][i]
        kijun_dist = ichi["price_kijun_dist_4h"][i]
        vr = vol["vol_ratio_3_24_4h"][i]
        if in_long:
            if kijun_dist is not None and kijun_dist < 0:
                in_long = False
        else:
            entry = (spread is not None and spread > 0 and kumo is not None and kumo > 0
                     and vr is not None and vr >= 1.0)
            if entry:
                in_long = True
        assert state_by_ts[ts] == (1 if in_long else 0)
    assert any(v == 1 for v in state_by_ts.values())
