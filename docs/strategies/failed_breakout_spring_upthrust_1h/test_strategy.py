import importlib.util
from pathlib import Path

import numpy as np
import polars as pl

_spec = importlib.util.spec_from_file_location("strategy_under_test", Path(__file__).with_name("strategy.py"))
strategy = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(strategy)


def _frame(opens, highs, lows, closes, volumes) -> pl.DataFrame:
    volumes = np.asarray(volumes, dtype=float)
    closes = np.asarray(closes, dtype=float)
    return pl.DataFrame({
        "open": opens, "high": highs, "low": lows, "close": closes, "volume": volumes,
        "quote_volume": volumes * closes, "buy_volume": volumes * 0.5, "sell_volume": volumes * 0.5,
    })


def _calm(n: int = 80) -> tuple[np.ndarray, ...]:
    closes = 100.0 + np.tile([0.1, -0.1], n // 2)
    opens = np.concatenate([[closes[0]], closes[:-1]])
    return opens, np.maximum(opens, closes) + 0.15, np.minimum(opens, closes) - 0.15, closes, np.full(n, 100.0)


def _with_last_bar(open_, high, low, close, volume) -> pl.DataFrame:
    opens, highs, lows, closes, volumes = _calm()
    return _frame(np.append(opens, open_), np.append(highs, high), np.append(lows, low), np.append(closes, close), np.append(volumes, volume))


def _side(bars: pl.DataFrame) -> np.ndarray:
    return strategy.signals(bars)["side"].to_numpy()


def test_long_when_the_low_is_pierced_and_the_close_returns_inside_with_volume():
    assert strategy._triggers(_with_last_bar(99.9, 100.4, 98.0, 100.2, 300.0))[-1] == 1


def test_short_when_the_high_is_pierced_and_the_close_returns_inside_with_volume():
    assert strategy._triggers(_with_last_bar(100.1, 102.0, 99.6, 99.8, 300.0))[-1] == -1


def test_no_trigger_when_the_close_stays_beyond_the_extreme():
    assert strategy._triggers(_with_last_bar(99.9, 100.0, 98.0, 98.5, 300.0))[-1] == 0


def test_no_trigger_without_volume():
    assert strategy._triggers(_with_last_bar(99.9, 100.4, 98.0, 100.2, 100.0))[-1] == 0


def test_no_trigger_when_the_bar_does_not_pierce_an_extreme():
    assert strategy._triggers(_with_last_bar(99.9, 100.2, 99.8, 100.0, 300.0))[-1] == 0


def test_side_holds_for_the_window_then_goes_flat(monkeypatch):
    opens, highs, lows, closes, volumes = _calm(120)
    trigger = np.zeros(120, dtype=np.int8)
    trigger[60] = 1
    monkeypatch.setattr(strategy, "_triggers", lambda _bars: trigger)
    side = _side(_frame(opens, highs, lows, closes, volumes))
    assert (side[60:60 + strategy.HOLD_BARS] == 1).all()
    assert not side[:60].any()
    assert not side[60 + strategy.HOLD_BARS:].any()


def test_side_goes_flat_after_the_stop_level_is_touched(monkeypatch):
    closes = np.concatenate([np.full(70, 100.0), np.full(50, 60.0)])
    opens = np.concatenate([[closes[0]], closes[:-1]])
    bars = _frame(opens, np.maximum(opens, closes) + 0.1, np.minimum(opens, closes) - 0.1, closes, np.full(120, 100.0))
    trigger = np.zeros(120, dtype=np.int8)
    trigger[68] = 1
    monkeypatch.setattr(strategy, "_triggers", lambda _bars: trigger)
    side = _side(bars)
    assert (side[68:70] == 1).all()
    assert not side[70:].any()


def test_signal_is_causal_on_truncated_history():
    rng = np.random.default_rng(23)
    n = 3000
    closes = 100 + np.cumsum(rng.normal(0, 0.5, n))
    opens = np.concatenate([[closes[0]], closes[:-1]])
    spread = rng.uniform(0.05, 0.8, n)
    bars = _frame(opens, np.maximum(opens, closes) + spread, np.minimum(opens, closes) - spread, closes, rng.uniform(30, 300, n))
    full = _side(bars)
    assert full.any()
    for cut in (800, 1500, 2200, 2999):
        assert np.array_equal(full[:cut], _side(bars.head(cut))), cut
