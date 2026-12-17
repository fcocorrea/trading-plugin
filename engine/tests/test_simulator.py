import math
from dataclasses import replace
from datetime import datetime, timedelta

import numpy as np
import polars as pl
import pytest

from trading_engine.backtest import analysis
from trading_engine.backtest.analysis import hold_baseline
from trading_engine.backtest.simulator import (
    Bars, ContractSpec, Costs, LadderLevel, SimConfig, SimResult, barrier_fill, position_quantity, simulate,
)

HOUR_US = 3_600_000_000
FREE = Costs(0.0, 0.0, 0.0)
FINE_LOTS = ContractSpec(contract_size=1.0, min_lot=0.001, lot_step=0.001, max_lot=1_000_000.0)


def cfg(**overrides) -> SimConfig:
    base = dict(initial_equity=1000.0, risk_per_trade=0.01, max_position=1.0, stop_atr=2.0, take_profit_atr=3.0,
                spec=FINE_LOTS, costs=FREE, leverage=None, loss_streak=0, pause_us=0, ladder=())
    return SimConfig(**{**base, **overrides})


def bars(opens, highs, lows, closes, side, atr=1.0) -> Bars:
    n = len(opens)
    return Bars(
        ts_us=(np.arange(n) + 1) * HOUR_US,
        open=np.array(opens, float), high=np.array(highs, float), low=np.array(lows, float),
        close=np.array(closes, float), atr=np.full(n, float(atr)), side=np.array(side, dtype=np.int8),
    )


def flat(n=6, price=100.0):
    return [price] * n


def test_long_take_profit_hand_computed():
    # Decision at bar 0 -> entry at the open of bar 1 (100). ATR 1: stop 98, target 103.
    # Risk 1% of 1000 = 10 over a 2.0 stop distance -> 5 units. Bar 2 reaches 103.5 -> target at 103.
    b = bars(opens=flat(), highs=[100, 101, 103.5, 100, 100, 100], lows=[100, 99.5, 100, 100, 100, 100],
             closes=flat(), side=[1, 1, 0, 0, 0, 0])
    r = simulate(b, 0, 6, cfg())
    (t,) = r.trades
    assert (t.side, t.qty, t.entry_price, t.exit_price, t.reason) == (1, 5.0, 100.0, 103.0, "take_profit")
    assert t.net == pytest.approx(15.0)
    assert r.equity[-1] == pytest.approx(1015.0)


def test_stop_settles_first_when_both_barriers_are_touched_in_one_bar():
    b = bars(opens=flat(), highs=[100, 104, 100, 100, 100, 100], lows=[100, 97, 100, 100, 100, 100],
             closes=flat(), side=[1, 0, 0, 0, 0, 0])
    (t,) = simulate(b, 0, 6, cfg()).trades
    assert (t.reason, t.exit_price) == ("stop_loss", 98.0)
    assert t.net == pytest.approx(-10.0)


def test_gap_through_the_stop_fills_at_the_open():
    b = bars(opens=[100, 100, 97, 100, 100, 100], highs=[100, 100, 97, 100, 100, 100],
             lows=[100, 99.5, 96, 100, 100, 100], closes=flat(), side=[1, 1, 0, 0, 0, 0])
    (t,) = simulate(b, 0, 6, cfg()).trades
    assert (t.reason, t.exit_price) == ("stop_loss", 97.0)
    assert t.net == pytest.approx(-15.0)


def test_entry_waits_for_the_next_tradable_bar_and_fills_at_its_open():
    # Decision at bar 0; bars 1-2 are a closed market, so the entry fills at the open of bar 3.
    b = replace(bars(opens=[100, 100, 100, 104, 104, 104], highs=[100, 100, 100, 105, 104, 104],
                     lows=[100, 100, 100, 103.5, 104, 104], closes=[100, 100, 100, 104, 104, 104], side=[1] * 6),
                tradable=np.array([True, False, False, True, True, True]))
    (t,) = simulate(b, 0, 6, cfg()).trades
    assert (t.entry_bar, t.entry_price) == (3, 104.0)


def test_closed_bar_does_not_touch_the_stop_and_the_reopening_gap_does():
    # Long from bar 1 at 100 (stop 98). Bars 2-3 print below the stop but are not tradable; the first
    # tradable bar opens at 96, through the stop, and the stop fills there.
    b = replace(bars(opens=[100, 100, 97.5, 97.5, 96, 96], highs=[100, 100.5, 97.5, 97.5, 96, 96],
                     lows=[100, 99.5, 97.5, 97.5, 95, 96], closes=[100, 100, 97.5, 97.5, 96, 96], side=[1, 1, 1, 1, 0, 0]),
                tradable=np.array([True, True, False, False, True, True]))
    (t,) = simulate(b, 0, 6, cfg()).trades
    assert (t.reason, t.exit_bar, t.exit_price) == ("stop_loss", 4, 96.0)


def test_signal_exit_waits_for_the_next_tradable_bar():
    b = replace(bars(opens=[100, 100, 100, 100, 103, 103], highs=[100, 100, 100, 100, 103, 103],
                     lows=[100, 100, 100, 100, 103, 103], closes=[100, 100, 100, 100, 103, 103], side=[1, 1, 0, 0, 0, 0]),
                tradable=np.array([True, True, True, False, True, True]))
    (t,) = simulate(b, 0, 6, cfg()).trades
    assert (t.reason, t.exit_bar, t.exit_price) == ("signal", 4, 103.0)


def test_exposure_is_signed_by_the_side_of_the_position():
    long = simulate(bars(opens=flat(), highs=flat(), lows=flat(), closes=flat(), side=[1] * 6), 0, 6, cfg())
    short = simulate(bars(opens=flat(), highs=flat(), lows=flat(), closes=flat(), side=[-1] * 6), 0, 6, cfg())
    assert long.exposure[2] > 0 and short.exposure[2] == pytest.approx(-long.exposure[2])


def test_hold_baseline_follows_the_sign_of_the_net_exposure_from_the_first_tradable_open():
    b = bars(opens=[100, 100, 105, 110], highs=[100, 100, 105, 110], lows=[100, 100, 105, 110],
             closes=[100, 100, 105, 110], side=[0] * 4)
    assert hold_baseline(b, [(0, 4)], cfg(), 0.5) == pytest.approx(0.05)
    assert hold_baseline(b, [(0, 4)], cfg(), -0.5) == pytest.approx(-0.05)
    closed_start = replace(b, tradable=np.array([False, False, True, True]))
    assert hold_baseline(closed_start, [(0, 4)], cfg(), 0.5) == pytest.approx(0.5 * (110 / 105 - 1))


def test_short_mirrors_the_long():
    b = bars(opens=flat(), highs=[100, 100.5, 100, 100, 100, 100], lows=[100, 99.5, 96.5, 100, 100, 100],
             closes=flat(), side=[-1, -1, 0, 0, 0, 0])
    (t,) = simulate(b, 0, 6, cfg()).trades
    assert (t.side, t.reason, t.exit_price) == (-1, "take_profit", 97.0)
    assert t.net == pytest.approx(15.0)


def test_costs_are_charged_on_every_fill():
    b = bars(opens=flat(), highs=[100, 101, 103.5, 100, 100, 100], lows=[100, 99.5, 100, 100, 100, 100],
             closes=flat(), side=[1, 1, 0, 0, 0, 0])
    costs = Costs(fee_maker_bps=2.0, fee_taker_bps=10.0, slippage_bps=5.0)
    (t,) = simulate(b, 0, 6, cfg(costs=costs)).trades
    entry = 100.0 * 1.0005
    target = entry + 3.0
    assert t.entry_price == pytest.approx(entry)
    assert t.exit_price == pytest.approx(target)
    entry_fee = t.qty * entry * 0.0010
    exit_fee = t.qty * target * 0.0002
    assert t.fees == pytest.approx(entry_fee + exit_fee)
    assert t.net == pytest.approx(t.qty * (target - entry) - entry_fee - exit_fee)


def test_size_below_the_minimum_lot_is_skipped_not_rounded_up():
    b = bars(opens=flat(), highs=flat(), lows=flat(), closes=flat(), side=[1, 0, 0, 0, 0, 0])
    big_lot = ContractSpec(contract_size=1.0, min_lot=10.0, lot_step=1.0, max_lot=100.0)
    r = simulate(b, 0, 6, cfg(spec=big_lot))
    assert r.trades == [] and r.skipped_min_lot == 1
    assert np.all(r.equity == 1000.0)


def test_quantity_is_rounded_down_to_the_lot_step_and_capped_by_concentration():
    spec = ContractSpec(contract_size=1.0, min_lot=0.1, lot_step=0.1, max_lot=100.0)
    assert position_quantity(1000.0, 100.0, 98.0, 0.01, cfg(spec=spec)) == pytest.approx(5.0)
    assert position_quantity(1000.0, 100.0, 98.7, 0.01, cfg(spec=spec)) == pytest.approx(7.6)
    capped = cfg(spec=spec, max_position=0.25)
    assert position_quantity(1000.0, 100.0, 98.0, 0.01, capped) == pytest.approx(2.5)


def test_open_position_closes_at_the_window_end():
    b = bars(opens=flat(), highs=flat(), lows=flat(), closes=[100, 100, 100, 100, 100, 101], side=[1] * 6)
    (t,) = simulate(b, 0, 6, cfg()).trades
    assert (t.reason, t.exit_price, t.exit_bar) == ("window_end", 101.0, 5)


def test_signal_change_exits_at_the_next_open():
    b = bars(opens=[100, 100, 100, 102, 102, 102], highs=[100, 100, 100, 102, 102, 102],
             lows=[100, 100, 100, 102, 102, 102], closes=[100, 100, 100, 102, 102, 102], side=[1, 1, 0, 0, 0, 0])
    (t,) = simulate(b, 0, 6, cfg()).trades
    assert (t.reason, t.exit_bar, t.exit_price) == ("signal", 3, 102.0)


def test_decisions_before_the_window_are_not_used():
    b = bars(opens=flat(), highs=flat(), lows=flat(), closes=flat(), side=[1, 1, 1, 0, 0, 0])
    assert simulate(b, 3, 6, cfg()).trades == []


def losing_series():
    # Three consecutive long signals; each entry is stopped out in the next bar.
    opens = [100] * 10
    highs = [100] * 10
    lows = [100, 97, 100, 97, 100, 97, 100, 97, 100, 100]
    return bars(opens, highs, lows, [100] * 10, side=[1, 0, 1, 0, 1, 0, 1, 0, 0, 0])


def test_losing_streak_pauses_new_entries_for_clock_time():
    r = simulate(losing_series(), 0, 10, cfg(loss_streak=1, pause_us=2 * HOUR_US))
    assert [t.entry_bar for t in r.trades] == [1, 5]
    free = simulate(losing_series(), 0, 10, cfg())
    assert len(free.trades) == 4


def test_drawdown_ladder_halts_after_the_terminate_level():
    ladder = (LadderLevel(0.005, "terminate"),)
    r = simulate(losing_series(), 0, 10, cfg(ladder=ladder))
    assert len(r.trades) == 1 and r.halted == "terminate"


def test_drawdown_ladder_halves_the_risk_after_the_reduce_level():
    ladder = (LadderLevel(0.005, "reduce_risk_50"),)
    r = simulate(losing_series(), 0, 10, cfg(ladder=ladder, risk_per_trade=0.01))
    first, second = r.trades[0], r.trades[1]
    assert second.qty < first.qty * 0.6


def test_stop_new_while_flat_ends_trading_for_the_window_and_says_so():
    ladder = (LadderLevel(0.005, "stop_new"),)
    r = simulate(losing_series(), 0, 10, cfg(ladder=ladder))
    assert len(r.trades) == 1 and r.halted == "stop_new"


def test_break_even_triggers_at_half_the_take_profit_and_covers_costs_long():
    # Entry bar 1 at open 100 (price 100.05 with slippage). ATR 1, stop 2 ATR, target 4 ATR.
    # Trigger at entry + 2 ATR = 102.05 (half of the 4 ATR take-profit); bar 2 reaches 102.5.
    # Bar 3 pulls back to 99.8 and must stop at the cost-covering break-even level with net ~ 0.
    costs = Costs(fee_maker_bps=2.0, fee_taker_bps=10.0, slippage_bps=5.0)
    b = bars(
        opens=[100.0, 100.0, 101.0, 101.5, 100.0, 100.0, 100.0],
        highs=[100.0, 101.0, 102.5, 101.6, 100.0, 100.0, 100.0],
        lows=[100.0, 99.8, 100.8, 99.8, 100.0, 100.0, 100.0],
        closes=[100.0, 100.5, 102.0, 99.9, 100.0, 100.0, 100.0],
        side=[1, 1, 1, 0, 0, 0, 0],
    )
    (t,) = simulate(b, 0, 7, cfg(
        costs=costs, stop_atr=2.0, take_profit_atr=4.0,
        break_even_trigger_atr=2.0, break_even_offset_atr=0.0,
    )).trades
    assert (t.reason, t.exit_bar) == ("stop_loss", 3)
    assert t.exit_price > t.entry_price
    assert t.net == pytest.approx(0.0, abs=1e-9)

    # Without the overlay the same pullback does not reach the original stop (entry - 2 ATR).
    (no_be,) = simulate(b, 0, 7, cfg(costs=costs, stop_atr=2.0, take_profit_atr=4.0)).trades
    assert (no_be.reason, no_be.exit_bar) == ("signal", 4)


def test_break_even_short_mirror_covers_costs():
    costs = Costs(fee_maker_bps=2.0, fee_taker_bps=10.0, slippage_bps=5.0)
    b = bars(
        opens=[100.0, 100.0, 99.0, 98.5, 100.0, 100.0, 100.0],
        highs=[100.0, 100.2, 99.2, 100.0, 100.0, 100.0, 100.0],
        lows=[100.0, 98.8, 97.5, 98.0, 100.0, 100.0, 100.0],
        closes=[100.0, 99.5, 97.8, 99.8, 100.0, 100.0, 100.0],
        side=[-1, -1, -1, 0, 0, 0, 0],
    )
    (t,) = simulate(b, 0, 7, cfg(
        costs=costs, stop_atr=2.0, take_profit_atr=4.0,
        break_even_trigger_atr=2.0, break_even_offset_atr=0.0,
    )).trades
    assert (t.side, t.reason, t.exit_bar) == (-1, "stop_loss", 3)
    assert t.exit_price < t.entry_price
    assert t.net == pytest.approx(0.0, abs=1e-9)


def test_break_even_does_not_move_the_stop_before_the_trigger():
    # Bar 2's high (102.0) is just below the 102.05 trigger; its low is below where break-even would
    # be, but above the original 98.05 stop, so the trade must stay open until the signal exit.
    costs = Costs(fee_maker_bps=2.0, fee_taker_bps=10.0, slippage_bps=5.0)
    b = bars(
        opens=[100.0, 100.0, 101.0, 101.0, 101.0, 100.0, 100.0],
        highs=[100.0, 101.0, 102.0, 101.0, 101.0, 100.0, 100.0],
        lows=[100.0, 99.8, 99.5, 99.5, 101.0, 100.0, 100.0],
        closes=[100.0, 100.5, 100.5, 100.5, 101.0, 100.0, 100.0],
        side=[1, 1, 1, 0, 0, 0, 0],
    )
    (t,) = simulate(b, 0, 7, cfg(
        costs=costs, stop_atr=2.0, take_profit_atr=4.0,
        break_even_trigger_atr=2.0, break_even_offset_atr=0.0,
    )).trades
    assert (t.reason, t.exit_bar) == ("signal", 4)


def test_break_even_offset_adds_a_further_profit_cushion():
    costs = Costs(fee_maker_bps=2.0, fee_taker_bps=10.0, slippage_bps=5.0)
    b = bars(
        opens=[100.0, 100.0, 101.0, 101.5, 100.0, 100.0, 100.0],
        highs=[100.0, 101.0, 102.5, 101.6, 100.0, 100.0, 100.0],
        lows=[100.0, 99.8, 100.8, 99.8, 100.0, 100.0, 100.0],
        closes=[100.0, 100.5, 102.0, 99.9, 100.0, 100.0, 100.0],
        side=[1, 1, 1, 0, 0, 0, 0],
    )
    (t,) = simulate(b, 0, 7, cfg(
        costs=costs, stop_atr=2.0, take_profit_atr=4.0,
        break_even_trigger_atr=2.0, break_even_offset_atr=0.1,
    )).trades
    slip, fee = 5.0 * 1e-4, 10.0 * 1e-4
    expected = t.qty * 0.1 * 1.0 * (1.0 - slip) * (1.0 - fee)
    assert (t.reason, t.exit_bar) == ("stop_loss", 3)
    assert t.net == pytest.approx(expected, rel=1e-9)


def test_break_even_gap_through_the_stop_fills_at_the_open():
    costs = Costs(fee_maker_bps=2.0, fee_taker_bps=10.0, slippage_bps=5.0)
    b = bars(
        opens=[100.0, 100.0, 101.0, 99.0, 100.0, 100.0, 100.0],
        highs=[100.0, 101.0, 102.5, 99.5, 100.0, 100.0, 100.0],
        lows=[100.0, 99.8, 100.8, 98.9, 100.0, 100.0, 100.0],
        closes=[100.0, 100.5, 102.0, 99.0, 100.0, 100.0, 100.0],
        side=[1, 1, 1, 0, 0, 0, 0],
    )
    (t,) = simulate(b, 0, 7, cfg(
        costs=costs, stop_atr=2.0, take_profit_atr=4.0,
        break_even_trigger_atr=2.0, break_even_offset_atr=0.0,
    )).trades
    assert (t.reason, t.exit_bar) == ("stop_loss", 3)
    assert t.exit_price == pytest.approx(99.0 * (1.0 - 5.0 * 1e-4))
    assert t.net < 0


def test_non_positive_stop_is_reported_apart_from_the_minimum_lot():
    b = bars(opens=flat(), highs=flat(), lows=flat(), closes=flat(), side=[1, 0, 0, 0, 0, 0], atr=60.0)
    r = simulate(b, 0, 6, cfg())
    assert r.trades == [] and r.skipped_invalid_stop == 1 and r.skipped_min_lot == 0


def test_scaled_costs_keep_the_mix_and_match_the_assumed_level():
    costs = Costs(fee_maker_bps=2.0, fee_taker_bps=10.0, slippage_bps=5.0)
    assert costs.scaled_to(costs.one_way_bps) == costs
    doubled = costs.scaled_to(2 * costs.one_way_bps)
    assert (doubled.fee_maker_bps, doubled.fee_taker_bps, doubled.slippage_bps) == (4.0, 20.0, 10.0)
    assert Costs(0.0, 0.0, 0.0).scaled_to(7.0) == Costs(7.0, 7.0, 0.0)


@pytest.mark.parametrize("side, expected", [
    (1, (98.0, "stop_loss")), (-1, (102.0, "stop_loss")),
])
def test_barrier_fill_stop_first_for_both_sides(side, expected):
    stop, target = (98.0, 103.0) if side > 0 else (102.0, 97.0)
    assert barrier_fill(side, 100.0, 104.0, 96.0, stop, target) == expected


def test_parity_with_ml4t_backtest_fills_and_costs():
    from ml4t.backtest import BacktestConfig, DataFeed, Engine, ExecutionMode, Strategy
    from ml4t.backtest.config import ShareType

    t0 = datetime(2024, 1, 1)
    opens = [100.0, 101.0, 102.0, 103.0, 104.0, 105.0, 106.0]
    highs = [o + 2 for o in opens]
    lows = [o - 2 for o in opens]
    closes = [o + 0.5 for o in opens]
    costs = Costs(fee_maker_bps=10.0, fee_taker_bps=10.0, slippage_bps=5.0)
    mine = simulate(bars(opens, highs, lows, closes, side=[0, 1, 1, 0, 0, 0, 0], atr=10.0), 0, 7,
                    cfg(costs=costs, take_profit_atr=10.0, stop_atr=2.0))
    (trade,) = mine.trades

    prices = pl.DataFrame({
        "timestamp": [t0 + timedelta(hours=i) for i in range(7)], "symbol": "X", "open": opens, "high": highs,
        "low": lows, "close": closes, "volume": 1000.0,
    })

    class Rules(Strategy):
        def __init__(self):
            self.calls = 0

        def on_data(self, timestamp, data, context, broker):
            self.calls += 1
            if self.calls == 2:
                broker.submit_order("X", trade.qty)
            if self.calls == 4:
                broker.close_position("X")

    config = BacktestConfig(initial_cash=1000.0, execution_mode=ExecutionMode.NEXT_BAR, commission_rate=0.001,
                            slippage_rate=0.0005, share_type=ShareType.FRACTIONAL, calendar="crypto")
    result = Engine(feed=DataFeed(prices_df=prices), strategy=Rules(), config=config).run()
    buy, sell = result.fills
    assert buy.price == pytest.approx(trade.entry_price)
    assert sell.price == pytest.approx(trade.exit_price)
    assert float(result["final_value"]) - 1000.0 == pytest.approx(trade.net)


NAN = math.nan


def structural(**overrides) -> SimConfig:
    return cfg(**{"stop_atr": None, "take_profit_atr": None, "structural_buffer_atr": 0.5, "reward_risk": 2.0,
                  **overrides})


def with_levels(b: Bars, levels) -> Bars:
    return replace(b, invalidation=np.array(levels, float))


def test_structural_stop_sits_beyond_the_level_and_the_target_at_twice_the_risk():
    # Decision at bar 0 names a swing low at 97: stop 97 - 0.5 ATR = 96.5. Fill at 100, so R = 3.5 and the
    # target is 100 + 2 x 3.5 = 107. Risk 10 over 3.5 -> 2.857 units. Bar 2 reaches 107.5 -> target at 107.
    b = with_levels(bars(opens=flat(), highs=[100, 101, 107.5, 100, 100, 100], lows=[100, 99, 100, 100, 100, 100],
                         closes=flat(), side=[1, 1, 0, 0, 0, 0]), [97, 97, NAN, NAN, NAN, NAN])
    (t,) = simulate(b, 0, 6, structural()).trades
    assert (t.reason, t.exit_price) == ("take_profit", 107.0)
    assert t.qty == pytest.approx(2.857)
    assert t.net == pytest.approx(2.857 * 7.0)


def test_structural_short_stops_beyond_the_swing_high():
    # Swing high 102: stop 102.5, R 2.5, target 95. Bar 2 trades up to 103 -> stopped at 102.5 for -1% of equity.
    b = with_levels(bars(opens=flat(), highs=[100, 101, 103, 100, 100, 100], lows=[100, 99, 99, 100, 100, 100],
                         closes=flat(), side=[-1, -1, 0, 0, 0, 0]), [102, 102, NAN, NAN, NAN, NAN])
    (t,) = simulate(b, 0, 6, structural()).trades
    assert (t.side, t.reason, t.exit_price, t.qty) == (-1, "stop_loss", 102.5, 4.0)
    assert t.net == pytest.approx(-10.0)


def test_open_gapping_through_the_structural_stop_skips_the_entry():
    # Swing low 99.8 -> stop 99.3; the next bar opens at 99, below it: the hypothesis is invalidated before entry.
    opens = [100, 99, 99, 99, 99, 99]
    b = with_levels(bars(opens=opens, highs=opens, lows=opens, closes=opens, side=[1, 0, 0, 0, 0, 0]),
                    [99.8, NAN, NAN, NAN, NAN, NAN])
    r = simulate(b, 0, 6, structural())
    assert r.trades == [] and r.skipped_invalid_stop == 1 and r.skipped_min_lot == 0


def test_missing_invalidation_level_skips_the_entry():
    b = with_levels(bars(opens=flat(), highs=flat(), lows=flat(), closes=flat(), side=[1, 0, 0, 0, 0, 0]),
                    [NAN] * 6)
    r = simulate(b, 0, 6, structural())
    assert r.trades == [] and r.skipped_invalid_stop == 1


def test_structural_method_needs_invalidation_levels():
    with pytest.raises(ValueError, match="invalidation"):
        simulate(bars(opens=flat(), highs=flat(), lows=flat(), closes=flat(), side=[1, 0, 0, 0, 0, 0]),
                 0, 6, structural())


def test_structural_break_even_triggers_at_one_r():
    # Stop 96.5, R 3.5: the trigger is 103.5. Bar 2 reaches 104, so from bar 3 the stop is the cost-free
    # level (the entry, without costs) and bar 3's dip to 99.9 closes the trade flat.
    b = with_levels(bars(opens=[100, 100, 101, 102, 100, 100], highs=[100, 101, 104, 102, 100, 100],
                         lows=[100, 99.5, 100.5, 99.9, 100, 100], closes=[100, 100.5, 103, 100, 100, 100],
                         side=[1, 1, 1, 0, 0, 0]), [97, 97, 97, NAN, NAN, NAN])
    (t,) = simulate(b, 0, 6, structural(break_even_trigger_r=1.0)).trades
    assert (t.reason, t.exit_bar, t.exit_price) == ("stop_loss", 3, 100.0)
    assert t.net == pytest.approx(0.0, abs=1e-9)
    (no_be,) = simulate(b, 0, 6, structural()).trades
    assert (no_be.reason, no_be.exit_bar) == ("signal", 4)


def test_random_timing_moves_the_structural_stop_distance_in_atr(monkeypatch):
    # The strategy's long names a level 3 ATR below the close. Wherever the rotation lands it, the level
    # must be 3 ATR below that bar's close, with that bar's ATR.
    n = 40
    closes = 100.0 + np.arange(n)
    side = np.zeros(n, dtype=np.int8)
    side[5] = 1
    levels = np.full(n, NAN)
    atr = 1.0 + 0.1 * np.arange(n)
    levels[5] = closes[5] - 3.0 * atr[5]
    b = Bars(ts_us=(np.arange(n) + 1) * HOUR_US, open=closes, high=closes + 1, low=closes - 1, close=closes,
             atr=atr, side=side, invalidation=levels)
    strategy = [simulate(b, 0, n, structural())]
    assert strategy[0].trades
    seen = []

    def capture(shifted, windows, config):
        (row,) = np.flatnonzero(shifted.side)
        seen.append((shifted.close[row] - shifted.invalidation[row]) / shifted.atr[row])
        return [SimResult(np.array([config.initial_equity]), np.zeros(1)) for _ in windows]

    monkeypatch.setattr(analysis, "run_windows", capture)
    analysis.random_timing_baseline(b, [(0, n)], structural(), strategy, draws=5, seed=1)
    assert seen == pytest.approx([3.0] * 5)
    assert np.array_equal(b.invalidation, levels, equal_nan=True)
