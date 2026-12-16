"""Tests of the rules in strategy.py and the causes of the feature families.

Run with the engine's interpreter and PYTHONPATH pointing at the plugin engine:
    python -m pytest experiments/gold_bollinger_rebound_reversion_4h -q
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


def _wave(n: int = 120, start: float = 2000.0) -> pl.DataFrame:
    i = np.arange(n, dtype=float)
    closes = start + 8.0 * np.sin(i * 0.5)
    return _bars(list(closes))


def _same(left: pl.Series, right: pl.Series) -> bool:
    a = left.cast(pl.Float64).to_numpy().astype(float)
    b = right.cast(pl.Float64).to_numpy().astype(float)
    return bool(np.allclose(a, b, rtol=0, atol=1e-9, equal_nan=True))


def test_contract_holds():
    out = strategy.signals(_wave())
    assert out.height == 120
    assert out["side"].dtype.is_integer()
    assert set(out["side"].unique().to_list()) <= {0, 1}


def test_oscillating_series_produces_long_events():
    out = strategy.signals(_wave())
    assert (out["side"] == 1).any()


def test_flat_market_stays_flat():
    bars = _bars([2000.0] * 120)
    assert strategy.signals(bars)["side"].to_list() == [0] * 120


def test_monotone_downtrend_has_no_long_events():
    bars = _bars(list(2000.0 - 1.0 * np.arange(120, dtype=float)))
    assert strategy.signals(bars)["side"].to_list() == [0] * 120


def test_zero_volume_bars_get_no_side():
    bars = _wave().with_columns(pl.lit(0.0).alias("volume"))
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
    bars = _wave()
    full = strategy.signals(bars)["side"].to_list()
    for cut in (50, 75, 100, 115):
        assert strategy.signals(bars.head(cut))["side"].to_list() == full[:cut]


def test_features_are_causal():
    bars = _wave()
    for fn in (features.bollinger_channel, features.volume_participation):
        full = fn(bars)
        for cut in (40, 80, 105):
            truncated = fn(bars.head(cut))
            for column in full.columns:
                if column == "ts":
                    continue
                assert _same(full[column].head(cut), truncated[column]), (fn.__name__, column, cut)


def test_signal_events_agree_with_the_declared_rules():
    bars = _wave()
    out = strategy.signals(bars)["side"].to_list()
    bb = features.bollinger_channel(bars)
    vol = features.volume_participation(bars)
    # every side=1 row must be inside a 6-executable-bar event started by a valid trigger
    in_event = 0
    checked = 0
    for i in range(bars.height):
        # emulate the same non-overlapping countdown over executable bars using trigger flags
        pctb = bb["pctb_20_4h"][i]
        delta = bb["pctb_delta_1_4h"][i]
        vr = vol["vol_ratio_3_24_4h"][i]
        ts = bars["ts"][i]
        execu = ts.weekday() < 5 and bars["volume"][i] > 0
        if in_event > 0:
            if execu:
                assert out[i] == 1
                in_event -= 1
                checked += 1
            else:
                assert out[i] == 0
            continue
        trigger = (execu and pctb is not None and 0.1 < pctb < 0.35 and delta is not None and delta > 0
                   and vr is not None and vr <= 1.2)
        if trigger:
            in_event = 6
            if execu:
                assert out[i] == 1
                in_event -= 1
                checked += 1
        else:
            assert out[i] == 0
    assert checked > 0
