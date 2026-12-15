from datetime import datetime, timedelta, timezone

import numpy as np
import polars as pl
import pytest

from trading_engine import mtf
from trading_engine.core.errors import TradingError

BASE = "15m"
HIGHER = "1h"


def _bars(n: int, start: datetime = datetime(2025, 1, 1, 0, 15, tzinfo=timezone.utc), seed: int = 1) -> pl.DataFrame:
    """15m bars stamped with their close time, with distinguishable OHLCV values."""
    rng = np.random.default_rng(seed)
    close = 100.0 + np.cumsum(rng.normal(0, 1, n))
    open_ = np.concatenate([[100.0], close[:-1]])
    return pl.DataFrame({
        "ts": [start + timedelta(minutes=15 * i) for i in range(n)],
        "open": open_,
        "high": np.maximum(open_, close) + rng.uniform(0.1, 1, n),
        "low": np.minimum(open_, close) - rng.uniform(0.1, 1, n),
        "close": close,
        "volume": rng.uniform(10, 100, n),
    }).with_columns(pl.col("ts").dt.replace_time_zone("UTC"))


def test_forming_bar_is_the_running_aggregate_of_the_hour():
    bars = _bars(16)
    forming = mtf.forming_bars(bars, BASE, HIGHER)
    first_hour = bars.head(4)
    assert forming["1h_bars_in_bucket"].to_list()[:5] == [1, 2, 3, 4, 1]
    assert forming["1h_open"][0] == first_hour["open"][0]
    assert forming["1h_high"][1] == first_hour["high"][:2].max()
    assert forming["1h_low"][2] == first_hour["low"][:3].min()
    assert forming["1h_close"][2] == first_hour["close"][2]
    assert forming["1h_volume"][3] == pytest.approx(first_hour["volume"].sum())
    assert forming["1h_high"][3] == first_hour["high"].max()


def test_closed_bar_is_the_previous_hour_until_the_next_close():
    bars = _bars(16)
    closed = mtf.closed_bars(bars, BASE, HIGHER)
    first_hour, second_hour = bars.slice(0, 4), bars.slice(4, 4)
    assert closed["1h_close"].head(3).null_count() == 3
    for row in (3, 4, 5, 6):
        assert closed["1h_close"][row] == first_hour["close"][3]
        assert closed["1h_high"][row] == first_hour["high"].max()
    assert closed["1h_close"][7] == second_hour["close"][3]
    assert closed["1h_volume"][7] == pytest.approx(second_hour["volume"].sum())


def test_bucket_cut_by_the_start_of_the_data_is_never_closed():
    start = datetime(2025, 1, 1, 0, 45, tzinfo=timezone.utc)
    bars = _bars(12, start=start)
    closed = mtf.closed_bars(bars, BASE, HIGHER)
    assert closed["1h_close"].head(5).null_count() == 5
    assert closed["1h_close"][5] == bars["close"][5]


def test_views_do_not_change_when_later_bars_are_removed():
    bars = _bars(300, seed=3)
    forming, closed = mtf.forming_bars(bars, BASE, "4h"), mtf.closed_bars(bars, BASE, "4h")
    for cut in (17, 64, 101, 250):
        head = bars.head(cut)
        assert mtf.forming_bars(head, BASE, "4h").equals(forming.head(cut))
        assert mtf.closed_bars(head, BASE, "4h").equals(closed.head(cut))


def test_on_closed_reads_only_closed_bars_and_holds_between_closes():
    bars = _bars(64, seed=5)
    aligned = mtf.on_closed(
        bars, BASE, HIGHER, lambda series: series.select(pl.col("close").ewm_mean(span=3, adjust=False).alias("ema_3"))
    )
    closes = bars.group_by_dynamic("ts", every="1h", closed="right", label="right").agg(pl.col("close").last())["close"]
    expected = closes.ewm_mean(span=3, adjust=False).to_list()
    values = aligned["1h_ema_3"].to_list()
    assert values[3] == pytest.approx(expected[0]) and values[6] == pytest.approx(expected[0])
    assert values[7] == pytest.approx(expected[1])
    assert values[2] is None


def test_on_closed_is_causal_when_the_history_is_truncated():
    bars = _bars(200, seed=7)

    def ema(series: pl.DataFrame) -> pl.DataFrame:
        return series.select(pl.col("close").ewm_mean(span=5, adjust=False).alias("ema_5"))

    full = mtf.on_closed(bars, BASE, "4h", ema)
    for cut in (33, 90, 151):
        assert mtf.on_closed(bars.head(cut), BASE, "4h", ema).equals(full.head(cut))


def test_a_higher_timeframe_must_be_a_larger_multiple_of_the_decision_timeframe():
    bars = _bars(8)
    with pytest.raises(TradingError):
        mtf.closed_bars(bars, "1h", BASE)
    with pytest.raises(TradingError):
        mtf.forming_bars(bars, BASE, BASE)
    with pytest.raises(TradingError):
        mtf.forming_bars(bars, BASE, "7h")


def test_indicator_must_keep_one_row_per_closed_higher_bar():
    with pytest.raises(TradingError):
        mtf.on_closed(_bars(32), BASE, HIGHER, lambda series: series.head(2).select("close"))
