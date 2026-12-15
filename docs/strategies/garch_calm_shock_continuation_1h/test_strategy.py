import importlib.util
from pathlib import Path

import numpy as np
import polars as pl

_spec = importlib.util.spec_from_file_location("strategy_under_test", Path(__file__).with_name("strategy.py"))
strategy = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(strategy)


def _bars(closes, volumes=None, half_range=0.1) -> pl.DataFrame:
    closes = np.asarray(closes, dtype=float)
    n = len(closes)
    opens = np.concatenate([[closes[0]], closes[:-1]])
    volumes = np.full(n, 100.0) if volumes is None else np.asarray(volumes, dtype=float)
    return pl.DataFrame({
        "open": opens,
        "high": np.maximum(opens, closes) + half_range,
        "low": np.minimum(opens, closes) - half_range,
        "close": closes,
        "volume": volumes,
        "quote_volume": volumes * closes,
        "buy_volume": volumes * 0.5,
        "sell_volume": volumes * 0.5,
    })


def _side(bars: pl.DataFrame) -> np.ndarray:
    return strategy.signals(bars)["side"].to_numpy()


def _shock(direction: int, volume: float = 300.0, size: float = 1.5) -> pl.DataFrame:
    n = 400
    rng = np.random.default_rng(5)
    closes = 100.0 * np.exp(np.cumsum(rng.normal(0, 0.0003, n)))
    closes[-1] = closes[-2] * np.exp(direction * size * 1e-2)
    volumes = np.full(n, 100.0)
    volumes[-1] = volume
    return _bars(closes, volumes)


def test_long_on_an_upward_shock_from_a_calm_regime_with_volume():
    assert strategy._triggers(_shock(+1))[-1] == 1


def test_short_on_a_downward_shock_from_a_calm_regime_with_volume():
    assert strategy._triggers(_shock(-1))[-1] == -1


def test_no_trigger_without_volume():
    assert strategy._triggers(_shock(+1, volume=100.0))[-1] == 0


def test_no_trigger_on_an_ordinary_move():
    assert strategy._triggers(_shock(+1, size=0.05))[-1] == 0


def test_variance_recursion_matches_the_declared_formula():
    close = np.array([100.0, 101.0, 100.5, 102.0])
    variance = strategy.features.garch_variance(close)
    r1 = np.log(101.0 / 100.0) * 1e4
    expected = strategy.features.OMEGA + strategy.features.ALPHA * r1 ** 2 + strategy.features.BETA * variance[1]
    assert np.isclose(variance[2], expected)


def test_side_holds_for_the_window_then_goes_flat(monkeypatch):
    bars = _bars(np.full(120, 100.0))
    trigger = np.zeros(120, dtype=np.int8)
    trigger[60] = 1
    monkeypatch.setattr(strategy, "_triggers", lambda _bars: trigger)
    side = _side(bars)
    assert (side[60:60 + strategy.HOLD_BARS] == 1).all()
    assert not side[:60].any()
    assert not side[60 + strategy.HOLD_BARS:].any()


def test_side_goes_flat_after_the_stop_level_is_touched(monkeypatch):
    bars = _bars(np.concatenate([np.full(70, 100.0), np.full(50, 60.0)]))
    trigger = np.zeros(120, dtype=np.int8)
    trigger[68] = 1
    monkeypatch.setattr(strategy, "_triggers", lambda _bars: trigger)
    side = _side(bars)
    assert (side[68:70] == 1).all()
    assert not side[70:].any()


def test_signal_is_causal_on_truncated_history():
    rng = np.random.default_rng(25)
    n = 3000
    closes = 100.0 * np.exp(np.cumsum(rng.standard_t(2.5, n) * 0.002))
    bars = _bars(closes, rng.uniform(30, 300, n), half_range=rng.uniform(0.05, 0.6, n))
    full = _side(bars)
    assert full.any()
    for cut in (800, 1500, 2200, 2999):
        assert np.array_equal(full[:cut], _side(bars.head(cut))), cut
