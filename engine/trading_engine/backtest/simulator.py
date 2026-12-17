"""Bar-level simulator: one symbol, one position at a time, decisions at the close of a bar and
fills at the next bar's open (execution_delay: next_bar_open).

Follows the book's reference code (https://github.com/stefan-jansen/machine-learning-for-trading):
- 19_risk_management/02_exit_strategies.py: ATR barriers fixed at entry and the gap-aware,
  stop-first barrier fill (a stop and a target touched in the same bar settle at the stop).
- 19_risk_management/03_position_sizing_mae_mfe.py: fixed fractional sizing, size = equity x risk /
  stop distance, capped by the concentration limit.
- 19_risk_management/10_ml4t_backtest_risk_demo.py: drawdown limit as an escalation ladder.
Deviation: it does not run on ml4t-backtest's engine. Cost sweeps and random baselines need hundreds
of runs, and lot rounding and ATR-at-entry semantics are explicit here. A parity test checks the
fills against ml4t-backtest.

Costs: market orders (entries, signal exits, stops) pay the taker fee and adverse slippage; a
take-profit is a resting limit order and pays the maker fee without slippage. PnL is in the quote
currency, treated as the account currency.

Stops: with the ATR method the stop sits `stop_atr` ATR from the fill and the target `take_profit_atr`
ATR away. With the structural method (`structural_buffer_atr` set) the strategy gives, at the decision
close, the price that invalidates its hypothesis (`Bars.invalidation`); the stop sits
`structural_buffer_atr` ATR beyond it and the target `reward_risk` times the actual fill-to-stop
distance (R) away. An entry whose stop is not usable (non-positive, missing, or on the wrong side of
the fill because the open gapped through it) is skipped and counted in `skipped_invalid_stop`.

Break-even (when `break_even_trigger_atr`, or `break_even_trigger_r` with the structural method, is
set): once price reaches the trigger in favour, the stop moves from the next bar (never intrabar) to
the smallest raw level whose market exit covers the entry fee, the exit taker fee and slippage, plus
`break_even_offset_atr` ATR of cushion.

Sessions: only tradable bars (`Bars.tradable`) fill orders or move barriers. Over a closed market
the position is held and marked at the last real close; the first bar that trades settles whatever
is pending at its open, which is where a weekend gap lands.

`SimResult.exposure` is signed: positive when long, negative when short.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field, replace

import numpy as np

BPS = 1e-4
EPS = 1e-9
NEVER = -(1 << 62)
HALTING_ACTIONS = ("unwind", "terminate")


@dataclass(frozen=True)
class Costs:
    fee_maker_bps: float
    fee_taker_bps: float
    slippage_bps: float

    @property
    def one_way_bps(self) -> float:
        return self.fee_taker_bps + self.slippage_bps

    def scaled_to(self, one_way_bps: float) -> "Costs":
        """The same mix of maker fee, taker fee and slippage at a different one-way cost. At the assumed
        one-way cost it is identical to `self`."""
        if self.one_way_bps <= 0:
            return Costs(one_way_bps, one_way_bps, 0.0)
        k = one_way_bps / self.one_way_bps
        return Costs(self.fee_maker_bps * k, self.fee_taker_bps * k, self.slippage_bps * k)


@dataclass(frozen=True)
class ContractSpec:
    contract_size: float
    min_lot: float
    lot_step: float
    max_lot: float


@dataclass(frozen=True)
class LadderLevel:
    drawdown: float
    action: str


@dataclass(frozen=True)
class SimConfig:
    initial_equity: float
    risk_per_trade: float
    max_position: float
    stop_atr: float | None                        # ATR method only
    take_profit_atr: float | None                 # ATR method only
    spec: ContractSpec
    costs: Costs
    leverage: float | None
    loss_streak: int
    pause_us: int
    ladder: tuple[LadderLevel, ...]
    break_even_trigger_atr: float | None = None   # ATR method; None = overlay disabled
    break_even_offset_atr: float = 0.0            # extra cushion beyond the cost-covering stop
    structural_buffer_atr: float | None = None    # set = structural method
    reward_risk: float | None = None              # structural method: target distance in R
    break_even_trigger_r: float | None = None     # structural method; None = overlay disabled

    @property
    def structural(self) -> bool:
        return self.structural_buffer_atr is not None

    def with_costs(self, costs: Costs) -> "SimConfig":
        return replace(self, costs=costs)


@dataclass(frozen=True)
class Bars:
    """Arrays aligned bar by bar. `ts_us` is the bar close time; `atr` and `side` are known at that close.

    `tradable[j]` says whether orders can fill on bar j: the market is open at its open and the bar
    traded, so its prices are real. A bar that is not tradable (a closed session, or a bar filled in
    with the last close because nothing traded) fills nothing: a pending entry or exit waits for the
    next tradable bar and fills at its open, and stops and targets are checked there, gap included.
    None means every bar is tradable.

    `invalidation[j]` is the structural level the strategy names at the close of bar j for the side it
    wants (below the close for a long, above it for a short); NaN where it wants no position. Only the
    structural stop method reads it."""

    ts_us: np.ndarray
    open: np.ndarray
    high: np.ndarray
    low: np.ndarray
    close: np.ndarray
    atr: np.ndarray
    side: np.ndarray
    tradable: np.ndarray | None = None
    invalidation: np.ndarray | None = None


@dataclass(frozen=True)
class Trade:
    entry_bar: int
    exit_bar: int
    side: int
    qty: float
    entry_price: float
    exit_price: float
    reason: str
    fees: float
    slippage: float
    net: float

    @property
    def bars_held(self) -> int:
        return self.exit_bar - self.entry_bar


@dataclass
class SimResult:
    equity: np.ndarray
    exposure: np.ndarray
    trades: list[Trade] = field(default_factory=list)
    skipped_min_lot: int = 0
    halted: str | None = None
    skipped_invalid_stop: int = 0


@dataclass
class _Position:
    side: int
    qty: float
    entry_price: float
    stop: float
    take_profit: float
    entry_bar: int
    entry_fee: float
    entry_slippage: float
    break_even_trigger: float | None = None
    break_even_stop: float | None = None
    break_even_done: bool = False


def barrier_fill(side: int, open_: float, high: float, low: float, stop: float, target: float):
    """Gap-aware barrier fill for one bar: (price, reason) or None. Stop first when both are touched."""
    if side > 0:
        if open_ <= stop:
            return open_, "stop_loss"
        if open_ >= target:
            return open_, "take_profit"
        if low <= stop:
            return stop, "stop_loss"
        if high >= target:
            return target, "take_profit"
        return None
    if open_ >= stop:
        return open_, "stop_loss"
    if open_ <= target:
        return open_, "take_profit"
    if high >= stop:
        return stop, "stop_loss"
    if low <= target:
        return target, "take_profit"
    return None


def break_even_stop_price(side: int, entry_price: float, qty: float, entry_fee: float,
                          atr: float, cfg: SimConfig) -> float:
    """Raw stop price whose market exit leaves zero net PnL: it covers the entry fee already paid,
    the exit taker fee and the adverse slippage on both fills. `offset_atr` adds a further cushion
    in the favourable direction. For a long the exit sells at stop*(1-slip); for a short it buys
    back at stop*(1+slip)."""
    if qty <= 0:
        return entry_price
    fee = cfg.costs.fee_taker_bps * BPS
    slip = cfg.costs.slippage_bps * BPS
    if side > 0:
        raw = (entry_price + entry_fee / qty) / ((1.0 - fee) * (1.0 - slip))
        return raw + cfg.break_even_offset_atr * atr
    raw = (entry_price - entry_fee / qty) / ((1.0 + fee) * (1.0 + slip))
    return raw - cfg.break_even_offset_atr * atr


def entry_barriers(side: int, price: float, atr: float, invalidation: float,
                   cfg: SimConfig) -> tuple[float, float, float | None] | None:
    """Stop, take-profit and break-even trigger fixed at an entry filled at `price`, or None when the
    stop is not usable: non-positive, or, with the structural method, missing or not beyond the fill
    (the open gapped through the invalidation level and its buffer)."""
    if cfg.structural:
        if not math.isfinite(invalidation):
            return None
        stop = invalidation - side * cfg.structural_buffer_atr * atr
        risk = side * (price - stop)
        if stop <= 0 or risk <= 0:
            return None
        trigger = None if cfg.break_even_trigger_r is None else price + side * cfg.break_even_trigger_r * risk
        return stop, price + side * cfg.reward_risk * risk, trigger
    stop = price - side * cfg.stop_atr * atr
    if stop <= 0:
        return None
    trigger = None if cfg.break_even_trigger_atr is None else price + side * cfg.break_even_trigger_atr * atr
    return stop, price + side * cfg.take_profit_atr * atr, trigger


def position_quantity(equity: float, price: float, stop: float, risk_fraction: float, cfg: SimConfig) -> float:
    """Quantity in base units, rounded down to the lot step. 0 when it is below the minimum lot:
    the trade is skipped, never rounded up. Risk runs from entry to stop with costs included."""
    c = cfg.costs
    if stop <= 0:
        return 0.0
    per_unit = (abs(price - stop) + price * c.fee_taker_bps * BPS + stop * (c.fee_taker_bps + c.slippage_bps) * BPS)
    if per_unit <= 0:
        return 0.0
    qty = min(equity * risk_fraction / per_unit, equity * cfg.max_position / price)
    if cfg.leverage:
        qty = min(qty, equity * cfg.leverage / price)
    spec = cfg.spec
    steps = math.floor(qty / spec.contract_size / spec.lot_step + EPS)
    lots = min(steps * spec.lot_step, spec.max_lot)
    if lots < spec.min_lot - EPS:
        return 0.0
    return lots * spec.contract_size


def _ladder_level(ladder: tuple[LadderLevel, ...], level: int, drawdown: float) -> int:
    """Escalates as drawdown reaches a threshold; a level clears when drawdown recovers below the
    previous level's threshold (below its own threshold for the first level)."""
    reached = max((i for i, lv in enumerate(ladder) if drawdown >= lv.drawdown), default=-1)
    if reached > level:
        return reached
    while level >= 0 and drawdown < (ladder[level - 1].drawdown if level > 0 else ladder[0].drawdown):
        level -= 1
    return level


def simulate(bars: Bars, lo: int, hi: int, cfg: SimConfig) -> SimResult:
    """Simulate bars [lo, hi) starting flat with `initial_equity`. The window ends flat: an open
    position closes at the last close. With `stop_new` active and no position open the drawdown can
    never recover, so the window is over for trading and `halted` says "stop_new"."""
    if cfg.structural and bars.invalidation is None:
        raise ValueError("the structural stop method needs Bars.invalidation")
    n = hi - lo
    costs = cfg.costs
    slip = costs.slippage_bps * BPS
    equity_curve = np.empty(n)
    exposure = np.zeros(n)
    decisions = np.flatnonzero(bars.side[lo:hi] != 0) + lo
    cash = cfg.initial_equity
    high_water = cash
    pos: _Position | None = None
    trades: list[Trade] = []
    skipped = 0
    skipped_invalid = 0
    streak = 0
    pause_until = NEVER
    level = -1
    halted: str | None = None

    def realize(p: _Position, ref: float, reason: str, bar: int, market: bool) -> float:
        nonlocal streak, pause_until
        price = ref * (1 - p.side * slip) if market else ref
        fee = p.qty * price * (costs.fee_taker_bps if market else costs.fee_maker_bps) * BPS
        gross = p.side * p.qty * (price - p.entry_price)
        net = gross - p.entry_fee - fee
        trades.append(Trade(p.entry_bar, bar, p.side, p.qty, p.entry_price, price, reason,
                            p.entry_fee + fee, p.entry_slippage + p.qty * abs(price - ref), net))
        streak = streak + 1 if net < 0 else 0
        if cfg.loss_streak and streak >= cfg.loss_streak:
            pause_until = int(bars.ts_us[bar]) + cfg.pause_us
            streak = 0
        return gross - fee

    j = lo
    while j < hi:
        open_, high, low, close = (float(bars.open[j]), float(bars.high[j]), float(bars.low[j]), float(bars.close[j]))
        tradable = bars.tradable is None or bool(bars.tradable[j])
        if j > lo and tradable:
            target = int(bars.side[j - 1])
            if pos is not None and (halted is not None or target != pos.side):
                cash += realize(pos, open_, "halt" if halted else "signal", j, market=True)
                pos = None
            atr = float(bars.atr[j - 1])
            blocked = (
                halted is not None
                or int(bars.ts_us[j - 1]) < pause_until
                or any(lv.action == "stop_new" for lv in cfg.ladder[: level + 1])
                or not (math.isfinite(atr) and atr > 0)
            )
            if pos is None and target != 0 and not blocked:
                price = open_ * (1 + target * slip)
                level_price = float(bars.invalidation[j - 1]) if bars.invalidation is not None else math.nan
                barriers = entry_barriers(target, price, atr, level_price, cfg)
                if barriers is None:
                    skipped_invalid += 1
                else:
                    stop, take_profit, be_trigger = barriers
                    reduce = any(lv.action == "reduce_risk_50" for lv in cfg.ladder[: level + 1])
                    qty = position_quantity(cash, price, stop, cfg.risk_per_trade * (0.5 if reduce else 1.0), cfg)
                    if qty > 0:
                        fee = qty * price * costs.fee_taker_bps * BPS
                        cash -= fee
                        be_stop = None if be_trigger is None else break_even_stop_price(target, price, qty, fee, atr, cfg)
                        pos = _Position(target, qty, price, stop, take_profit, j,
                                        fee, qty * abs(price - open_), be_trigger, be_stop, False)
                    else:
                        skipped += 1
        if pos is not None and tradable:
            fill = barrier_fill(pos.side, open_, high, low, pos.stop, pos.take_profit)
            if fill is not None:
                price, reason = fill
                cash += realize(pos, price, reason, j, market=reason == "stop_loss")
                pos = None
        # Break-even is updated from the bar's extreme and applies from the next bar, never intrabar,
        # so an unknown OHLC path order cannot be used to favour the position. If the original stop or
        # the target was touched on this bar, the barrier block above already settled the trade.
        if (pos is not None and tradable and not pos.break_even_done and pos.break_even_trigger is not None
                and pos.break_even_stop is not None):
            if pos.side > 0 and high >= pos.break_even_trigger:
                pos.stop = max(pos.stop, pos.break_even_stop)
                pos.break_even_done = True
            elif pos.side < 0 and low <= pos.break_even_trigger:
                pos.stop = min(pos.stop, pos.break_even_stop)
                pos.break_even_done = True
        if pos is not None and j == hi - 1:
            cash += realize(pos, close, "window_end", j, market=True)
            pos = None
        marked = cash + (pos.side * pos.qty * (close - pos.entry_price) if pos is not None else 0.0)
        equity_curve[j - lo] = marked
        if pos is not None:
            exposure[j - lo] = pos.side * pos.qty * close / marked
        high_water = max(high_water, marked)
        level = _ladder_level(cfg.ladder, level, 1 - marked / high_water)
        if halted is None and level >= 0:
            halted = next((lv.action for lv in cfg.ladder[: level + 1] if lv.action in HALTING_ACTIONS), None)
        if halted is None and pos is None and any(lv.action == "stop_new" for lv in cfg.ladder[: level + 1]):
            halted = "stop_new"
        if pos is not None:
            j += 1
            continue
        if halted is not None:
            nxt = hi
        else:
            k = int(np.searchsorted(decisions, j))
            nxt = int(decisions[k]) + 1 if k < len(decisions) else hi
        nxt = min(nxt, hi)
        equity_curve[j + 1 - lo: nxt - lo] = cash
        j = nxt
    return SimResult(equity_curve, exposure, trades, skipped, halted, skipped_invalid)
