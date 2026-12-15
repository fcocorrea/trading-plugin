import importlib.util
from pathlib import Path

import numpy as np
import polars as pl

_spec = importlib.util.spec_from_file_location("strategy_under_test", Path(__file__).with_name("strategy.py"))
strategy = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(strategy)


def _bars(closes, volumes=None, buy_share=None, half_range=0.1, highs=None, lows=None) -> pl.DataFrame:
    closes = np.asarray(closes, dtype=float)
    n = len(closes)
    opens = np.concatenate([[closes[0]], closes[:-1]])
    volumes = np.full(n, 100.0) if volumes is None else np.asarray(volumes, dtype=float)
    share = np.full(n, 0.5) if buy_share is None else np.asarray(buy_share, dtype=float)
    high = np.maximum(opens, closes) + half_range if highs is None else np.asarray(highs, dtype=float)
    low = np.minimum(opens, closes) - half_range if lows is None else np.asarray(lows, dtype=float)
    return pl.DataFrame({
        "open": opens, "high": high, "low": low, "close": closes, "volume": volumes,
        "quote_volume": volumes * closes, "buy_volume": volumes * share, "sell_volume": volumes * (1 - share),
    })


def _side(bars: pl.DataFrame) -> np.ndarray:
    return strategy.signals(bars)["side"].to_numpy()


def _with_trigger(monkeypatch, n: int, at: int, direction: int):
    trigger = np.zeros(n, dtype=np.int8)
    trigger[at] = direction
    monkeypatch.setattr(strategy, "_triggers", lambda _bars: trigger)


def test_side_holds_for_the_window_then_goes_flat(monkeypatch):
    bars = _bars(np.full(120, 100.0))
    _with_trigger(monkeypatch, 120, 60, 1)
    side = _side(bars)
    assert (side[60:60 + strategy.HOLD_BARS] == 1).all()
    assert not side[:60].any()
    assert not side[60 + strategy.HOLD_BARS:].any()


def test_side_goes_flat_after_the_stop_level_is_touched(monkeypatch):
    bars = _bars(np.concatenate([np.full(70, 100.0), np.full(50, 60.0)]))
    _with_trigger(monkeypatch, 120, 68, 1)
    side = _side(bars)
    assert (side[68:70] == 1).all()
    assert not side[70:].any()


def test_short_side_goes_flat_after_the_stop_level_is_touched(monkeypatch):
    bars = _bars(np.concatenate([np.full(70, 100.0), np.full(50, 140.0)]))
    _with_trigger(monkeypatch, 120, 68, -1)
    side = _side(bars)
    assert (side[68:70] == -1).all()
    assert not side[70:].any()


def test_signal_is_causal_on_truncated_history():
    rng = np.random.default_rng(51)
    n = 3000
    closes = 100 + np.cumsum(rng.normal(0, 0.5, n))
    bars = _bars(closes, rng.uniform(30, 300, n), rng.uniform(0.2, 0.8, n), half_range=rng.uniform(0.05, 0.6, n))
    full = _side(bars)
    assert full.any()
    for cut in (800, 1500, 2200, 2999):
        assert np.array_equal(full[:cut], _side(bars.head(cut))), cut


def _marubozu(direction: int, volume: float = 300.0, wide: float = 6.0) -> pl.DataFrame:
    closes = 100.0 + np.tile([0.1, -0.1], 40)
    opens = np.concatenate([[closes[0]], closes[:-1]])
    highs = np.maximum(opens, closes) + 0.15
    lows = np.minimum(opens, closes) - 0.15
    last_close = 100.0 + direction * wide
    open_last = 100.0
    highs = np.concatenate([highs, [max(open_last, last_close) + 0.05 * wide]])
    lows = np.concatenate([lows, [min(open_last, last_close) - 0.05 * wide]])
    closes = np.concatenate([closes, [last_close]])
    volumes = np.concatenate([np.full(80, 100.0), [volume]])
    return _bars(closes, volumes, highs=highs, lows=lows)


def test_long_on_a_wide_bar_closing_at_its_high_with_volume():
    assert strategy._triggers(_marubozu(+1))[-1] == 1


def test_short_on_a_wide_bar_closing_at_its_low_with_volume():
    assert strategy._triggers(_marubozu(-1))[-1] == -1


def test_no_trigger_without_volume():
    assert strategy._triggers(_marubozu(+1, volume=100.0))[-1] == 0


def test_no_trigger_on_a_narrow_bar():
    assert strategy._triggers(_marubozu(+1, wide=0.4))[-1] == 0
