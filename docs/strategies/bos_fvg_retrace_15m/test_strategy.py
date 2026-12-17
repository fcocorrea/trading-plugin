import importlib.util
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import polars as pl
import pytest

_spec = importlib.util.spec_from_file_location(f"{Path(__file__).parent.name}_strategy_under_test",
                                               Path(__file__).with_name("strategy.py"))
strategy = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(strategy)
features = strategy.features

NEW_YORK = ZoneInfo("America/New_York")
UTC = timezone.utc
FIRST = date(2024, 2, 5)
TRADE_DAY = date(2024, 2, 8)
N_DAYS = 5


def build(scenario) -> pl.DataFrame:
    """Bars of the decision cadence from 00:00 New York of FIRST (Monday) for N_DAYS weekdays. `scenario(local_open)`
    returns (close, tick volume) for the bars it shapes and None elsewhere; those bars hold the last level with closes
    alternating +-0.02 and tick volume 100, so they form no swing. Opens sit 30% of the way from the previous close,
    highs and lows 0.02 beyond the body."""
    bar = timedelta(minutes=features.BAR_MINUTES)
    start = datetime(FIRST.year, FIRST.month, FIRST.day, tzinfo=NEW_YORK).astimezone(UTC)
    rows, level, previous = [], 100.0, 100.0
    for i in range(N_DAYS * 24 * 60 // features.BAR_MINUTES):
        opened = start + i * bar
        shaped = scenario(opened.astimezone(NEW_YORK))
        if shaped is None:
            close, volume = level + (0.02 if i % 2 else -0.02), 100.0
        else:
            close, volume = shaped
            level = close
        o = previous + 0.3 * (close - previous)
        rows.append((opened + bar, o, max(o, close) + 0.02, min(o, close) - 0.02, close, volume))
        previous = close
    ts, o, h, l, c, v = zip(*rows)
    return pl.DataFrame({"ts": ts, "open": o, "high": h, "low": l, "close": c, "volume": v}).with_columns(
        pl.col("ts").dt.replace_time_zone("UTC").dt.cast_time_unit("us"))


def cash_path(closes, heavy=(), day=TRADE_DAY, heavy_volume=300.0):
    """Scenario shaping the first cash bars of `day`: close k for the bar k bars after 09:30, tick volume heavy_volume
    on the bars listed in `heavy`."""
    def scenario(local):
        k = (local.hour * 60 + local.minute - features.OPEN_MINUTE) // features.BAR_MINUTES
        if local.date() == day and local.hour * 60 + local.minute >= features.OPEN_MINUTE and k < len(closes):
            return closes[k], heavy_volume if k in heavy else 100.0
        return None
    return scenario


def cash_row(view: pl.DataFrame, k: int, day=TRADE_DAY) -> int:
    minute = features.OPEN_MINUTE + k * features.BAR_MINUTES
    rows = view.with_row_index("i").filter((pl.col("day") == day) & (pl.col("open_minute") == minute))["i"]
    return int(rows[0])


def entries(bars):
    return strategy.triggers(features.session_view(bars))


def assert_causal(bars, families, cuts):
    for cut in cuts:
        full, part = strategy.signals(bars), strategy.signals(bars.head(cut))
        assert np.array_equal(full["side"].to_numpy()[:cut], part["side"].to_numpy()), cut
        assert np.allclose(full["invalidation"].to_numpy()[:cut], part["invalidation"].to_numpy(), equal_nan=True), cut
        for family in families:
            whole, truncated = family(bars).head(cut), family(bars.head(cut))
            for column in whole.columns:
                assert np.allclose(whole[column].to_numpy(), truncated[column].to_numpy(), equal_nan=True), (cut, column)


def assert_held_then_flat(bars, direction):
    out = strategy.signals(bars)
    side, level = out["side"].to_numpy(), out["invalidation"].to_numpy()
    held = np.flatnonzero(side)
    assert held.size and (side[held] == direction).all()
    assert np.isnan(level[side == 0]).all()
    view = features.session_view(bars)
    assert (view["open_minute"].to_numpy()[held] <= features.LAST_HOLD_OPEN).all()


def trade_day_cuts(bars, ks):
    view = features.session_view(bars)
    return [cash_row(view, k) + 1 for k in ks]


PATH = [100.3, 100.6, 100.3, 100.1, 100.0, 100.2, 101.2, 101.6, 101.0, 100.3, 100.05]
DISPLACEMENT, RETRACE = 6, 8


def test_long_on_first_retrace_into_a_bos_fvg():
    bars = build(cash_path(PATH, heavy={DISPLACEMENT}))
    view = features.session_view(bars)
    side, level = entries(bars)
    (row,) = (int(r) for r in np.flatnonzero(side))
    assert row == cash_row(view, RETRACE) and side[row] == 1
    assert level[row] == pytest.approx(view["low"][cash_row(view, DISPLACEMENT - 1)])
    assert view["low"][cash_row(view, DISPLACEMENT + 1)] > view["high"][cash_row(view, DISPLACEMENT - 1)]


def test_short_mirrors_it():
    side, _ = entries(build(cash_path([200.0 - c for c in PATH], heavy={DISPLACEMENT})))
    assert side[np.flatnonzero(side)].tolist() == [-1]


def test_no_trade_on_a_light_displacement():
    assert not entries(build(cash_path(PATH)))[0].any()


def test_no_trade_without_a_break_of_structure():
    no_swing = [100.0, 100.0, 100.0, 100.0, 100.0] + PATH[5:]
    assert not entries(build(cash_path(no_swing, heavy={DISPLACEMENT})))[0].any()


def test_side_is_held_and_flat_after():
    assert_held_then_flat(build(cash_path(PATH, heavy={DISPLACEMENT})), 1)


def test_signal_and_features_are_causal_on_truncated_history():
    bars = build(cash_path(PATH, heavy={DISPLACEMENT}))
    assert_causal(bars, (features.fvg_retrace, features.volume_ratio), trade_day_cuts(bars, (5, 7, 8, 9, 20)))
