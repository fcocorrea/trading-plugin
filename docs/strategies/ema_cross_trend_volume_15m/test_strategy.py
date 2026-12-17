import importlib.util
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import polars as pl
import pytest

_spec = importlib.util.spec_from_file_location("ema_cross_strategy_under_test", Path(__file__).with_name("strategy.py"))
strategy = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(strategy)
features = strategy.features

NEW_YORK = ZoneInfo("America/New_York")
UTC = timezone.utc
BAR = timedelta(minutes=15)
FIRST = date(2024, 2, 5)
TRADE_DAY = date(2024, 2, 12)
N_DAYS = 8
CROSS_VOLUME_BAR = 8


def _bars(drift=0.02, cross_volume=300.0, sign=1.0) -> pl.DataFrame:
    """15m bars from 00:00 New York of FIRST. Cash bars of the sessions before TRADE_DAY drift by `drift` a bar (a
    rising 80-bar EMA); on TRADE_DAY the cash closes dip for six bars and then rise, so the 9-bar EMA crosses the 21-bar
    EMA; bar CROSS_VOLUME_BAR onward of that session has `cross_volume` tick volume. Mirrored around 100 when sign is -1."""
    start = datetime(FIRST.year, FIRST.month, FIRST.day, tzinfo=NEW_YORK).astimezone(UTC)
    rows, level, previous = [], 100.0, 100.0
    for i in range(N_DAYS * 96):
        opened = start + i * BAR
        local = opened.astimezone(NEW_YORK)
        k = (local.hour * 60 + local.minute - features.OPEN_MINUTE) // 15
        cash = 0 <= k <= 25 and local.weekday() < 5
        volume = 100.0
        if cash and local.date() == TRADE_DAY:
            level += -0.25 if k < 6 else 0.3
            volume = cross_volume if k >= CROSS_VOLUME_BAR else 100.0
        elif cash:
            level += drift
        close = 100.0 + sign * (level - 100.0) + (0.02 if i % 2 else -0.02)
        o = previous + 0.3 * (close - previous)
        rows.append((opened + BAR, o, max(o, close) + 0.02, min(o, close) - 0.02, close, volume))
        previous = close
    ts, o, h, l, c, v = zip(*rows)
    return pl.DataFrame({"ts": ts, "open": o, "high": h, "low": l, "close": c, "volume": v}).with_columns(
        pl.col("ts").dt.replace_time_zone("UTC").dt.cast_time_unit("us"))


def _entries(bars):
    return strategy.triggers(features.session_view(bars))


def test_emas_run_on_cash_bars_only():
    view = features.session_view(_bars())
    assert view.filter(~pl.col("is_cash"))["ema_fast"].null_count() == view.filter(~pl.col("is_cash")).height


def test_long_on_the_cross_with_the_trend_and_volume():
    bars = _bars()
    view = features.session_view(bars)
    side, level = _entries(bars)
    (row,) = (int(r) for r in np.flatnonzero(side))
    assert side[row] == 1
    assert view["day"][row] == TRADE_DAY
    assert view["ema_fast"][row] > view["ema_slow"][row] and view["previous_spread"][row] <= 0
    session = view.with_row_index("i").filter((pl.col("day") == TRADE_DAY) & pl.col("is_cash") & (pl.col("i") <= row))
    assert level[row] == pytest.approx(min(session["low"].tail(5).to_list()))


def test_down_trend_mirrors_it_with_a_short():
    side, level = _entries(_bars(sign=-1.0))
    (row,) = (int(r) for r in np.flatnonzero(side))
    assert side[row] == -1


def test_no_trade_against_the_trend():
    assert not _entries(_bars(drift=-0.02))[0].any()


def test_no_trade_on_a_light_cross_bar():
    assert not _entries(_bars(cross_volume=100.0))[0].any()


def test_side_and_invalidation_are_held_and_flat_after_the_hold_window():
    bars = _bars()
    out = strategy.signals(bars)
    side, level = out["side"].to_numpy(), out["invalidation"].to_numpy()
    held = np.flatnonzero(side)
    assert held.size and (side[held] == 1).all()
    assert np.isnan(level[side == 0]).all()
    view = features.session_view(bars)
    assert (view["open_minute"].to_numpy()[held] <= features.LAST_HOLD_OPEN).all()


@pytest.mark.parametrize("cut", [600, 700, 712, 730])
def test_signal_and_features_are_causal_on_truncated_history(cut):
    bars = _bars()
    full, part = strategy.signals(bars), strategy.signals(bars.head(cut))
    assert np.array_equal(full["side"].to_numpy()[:cut], part["side"].to_numpy())
    assert np.allclose(full["invalidation"].to_numpy()[:cut], part["invalidation"].to_numpy(), equal_nan=True)
    for family in (features.ema_spread, features.trend_slope, features.volume_ratio):
        whole, truncated = family(bars).head(cut), family(bars.head(cut))
        for column in whole.columns:
            assert np.allclose(whole[column].to_numpy(), truncated[column].to_numpy(), equal_nan=True), column
