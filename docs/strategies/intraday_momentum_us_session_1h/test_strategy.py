import importlib.util
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import polars as pl
import pytest

_spec = importlib.util.spec_from_file_location("strategy_under_test", Path(__file__).with_name("strategy.py"))
strategy = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(strategy)

FIRST_CLOSE = datetime(2024, 1, 1, 1, tzinfo=timezone.utc)
CALM_DAYS = 40
DECISION = CALM_DAYS * 24 + 13


def _bars(closes, volumes, spread=0.1) -> pl.DataFrame:
    closes = np.asarray(closes, dtype=float)
    volumes = np.asarray(volumes, dtype=float)
    opens = np.concatenate([[closes[0]], closes[:-1]])
    return pl.DataFrame({
        "ts": [FIRST_CLOSE + timedelta(hours=i) for i in range(len(closes))],
        "open": opens, "high": np.maximum(opens, closes) + spread, "low": np.minimum(opens, closes) - spread,
        "close": closes, "volume": volumes,
        "quote_volume": volumes * closes, "buy_volume": volumes * 0.5, "sell_volume": volumes * 0.5,
    })


def _day_with(step: float, volume: float, giveback: float = 0.0) -> pl.DataFrame:
    calm = 100.0 + np.tile([0.3, -0.3], CALM_DAYS * 12)
    path = calm[-1] + step * np.arange(1, 15)
    path[-1] -= giveback
    rest = np.full(10, path[-1])
    closes = np.concatenate([calm, path, rest])
    volumes = np.concatenate([np.full(CALM_DAYS * 24, 100.0), np.full(14, volume), np.full(10, 100.0)])
    return _bars(closes, volumes)


def test_the_decision_row_is_the_bar_closing_at_14_utc():
    bars = _day_with(0.2, 150.0)
    assert bars["ts"][DECISION].hour == 14
    assert strategy.features.bars_into_day(bars)[DECISION] == 14


def test_long_when_the_day_is_up_near_its_high_on_volume():
    trigger = strategy._triggers(_day_with(0.2, 150.0))
    assert trigger[DECISION] == 1
    assert np.flatnonzero(trigger).tolist() == [DECISION]


def test_short_when_the_day_is_down_near_its_low_on_volume():
    assert strategy._triggers(_day_with(-0.2, 150.0))[DECISION] == -1


def test_no_trigger_without_volume():
    assert strategy._triggers(_day_with(0.2, 60.0))[DECISION] == 0


def test_no_trigger_when_the_day_gave_the_move_back():
    assert strategy._triggers(_day_with(0.2, 150.0, giveback=2.0))[DECISION] == 0


def test_side_holds_until_the_end_of_the_day():
    side = strategy.signals(_day_with(0.2, 150.0))["side"].to_numpy()
    assert (side[DECISION:DECISION + strategy.HOLD_BARS] == 1).all()
    assert not side[:DECISION].any()


@pytest.mark.parametrize("cut", [900, 1600, 2400, 2999])
def test_signal_is_causal_on_truncated_history(cut):
    rng = np.random.default_rng(31)
    n = 3000
    closes = 100 * np.cumprod(1 + rng.normal(0, 0.006, n))
    bars = _bars(closes, rng.uniform(30, 300, n), spread=0.2)
    full = strategy.signals(bars)["side"].to_numpy()
    assert full.any()
    assert np.array_equal(full[:cut], strategy.signals(bars.head(cut))["side"].to_numpy())
    checks = (
        (strategy.features.day_move, "1d_ret_so_far_atr"),
        (strategy.features.day_position, "1d_close_position_so_far"),
        (strategy.features.day_volume, "1d_volume_so_far_ratio_20"),
    )
    for family, column in checks:
        whole = family(bars)[column].head(cut).to_numpy()
        truncated = family(bars.head(cut))[column].to_numpy()
        assert np.allclose(whole, truncated, equal_nan=True), column
