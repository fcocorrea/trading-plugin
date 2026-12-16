import numpy as np
import polars as pl
import pytest

from trading_engine.core.errors import TradingError
from trading_engine.indicators import atr


def test_atr_ignores_bars_without_trades():
    bars = pl.DataFrame({
        "open": [10.0, 10.0, 10.0, 12.0, 12.0], "high": [11.0, 10.0, 10.0, 14.0, 13.0],
        "low": [9.0, 10.0, 10.0, 11.0, 12.0], "close": [10.0, 10.0, 10.0, 12.0, 12.0],
        "volume": [5.0, 0.0, 0.0, 5.0, 5.0],
    })
    values = atr(bars, 2).to_list()
    # true ranges of the traded bars: 2 (first), 4 (gap from 10 to a high of 14), 1 -> means of two: null, 3, 2.5
    assert values[:3] == [None, None, None]
    assert values[3] == pytest.approx(3.0) and values[4] == pytest.approx(2.5)


def test_atr_carries_its_last_value_over_bars_without_trades():
    bars = pl.DataFrame({
        "open": [10.0, 10.0, 11.0, 11.0, 11.0], "high": [11.0, 12.0, 11.0, 11.0, 12.0],
        "low": [9.0, 10.0, 11.0, 11.0, 10.0], "close": [10.0, 11.0, 11.0, 11.0, 11.0],
        "volume": [5.0, 5.0, 0.0, 0.0, 5.0],
    })
    values = atr(bars, 2).to_list()
    assert values[2] == values[3] == values[1] == pytest.approx(2.0)


def test_atr_does_not_change_when_later_bars_are_removed():
    rng = np.random.default_rng(11)
    close = 100.0 + np.cumsum(rng.normal(0, 1, 300))
    bars = pl.DataFrame({
        "open": close, "high": close + rng.uniform(0, 2, 300), "low": close - rng.uniform(0, 2, 300),
        "close": close, "volume": np.where(rng.uniform(size=300) < 0.2, 0.0, 1.0),
    })
    full = atr(bars, 14)
    for cut in (20, 150, 299):
        assert atr(bars.head(cut), 14).equals(full.head(cut))


@pytest.mark.parametrize("period", [0, -1, 2.5, True])
def test_atr_period_must_be_a_positive_integer(period):
    bars = pl.DataFrame({"open": [1.0], "high": [1.0], "low": [1.0], "close": [1.0], "volume": [1.0]})
    with pytest.raises(TradingError, match="period"):
        atr(bars, period)
