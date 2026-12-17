"""Checks around a backtest: the cost sweep, the break-even cost, and two baselines that say whether
the result is better than what the same exits and the same exposure give without the signal's timing
(ML4T 19_risk_management/02_exit_strategies.py, takeaway 2: test exits on entries that carry no edge)."""
from __future__ import annotations

from dataclasses import replace

import numpy as np

from .metrics import compound, fold_returns, run_windows
from .simulator import BPS, Bars, SimConfig, SimResult

BREAK_EVEN_CAP_BPS = 1000.0
BREAK_EVEN_TOLERANCE_BPS = 0.05


def _net_return(bars: Bars, windows: list[tuple[int, int]], cfg: SimConfig, one_way_bps: float) -> float:
    results = run_windows(bars, windows, cfg.with_costs(cfg.costs.scaled_to(one_way_bps)))
    return compound(fold_returns(results, cfg.initial_equity))


def cost_sweep(bars: Bars, windows: list[tuple[int, int]], cfg: SimConfig, grid: list[float]) -> list[dict]:
    """Net return at a one-way cost of c bps, keeping the proportions of maker fee, taker fee and
    slippage, so the level equal to the assumed cost reproduces the backtest."""
    return [{"one_way_bps": float(c), "net_return": _net_return(bars, windows, cfg, float(c))} for c in grid]


def break_even_cost_bps(bars: Bars, windows: list[tuple[int, int]], cfg: SimConfig) -> float | None:
    """Largest one-way cost for which the net return stays positive, by bisection (it assumes the net
    return falls as costs rise). 0 when it is not positive even without costs; None when it stays
    positive at the cap."""
    if _net_return(bars, windows, cfg, 0.0) <= 0:
        return 0.0
    if _net_return(bars, windows, cfg, BREAK_EVEN_CAP_BPS) > 0:
        return None
    low, high = 0.0, BREAK_EVEN_CAP_BPS
    while high - low > BREAK_EVEN_TOLERANCE_BPS:
        mid = (low + high) / 2
        low, high = (mid, high) if _net_return(bars, windows, cfg, mid) > 0 else (low, mid)
    return low


def random_timing_baseline(bars: Bars, windows: list[tuple[int, int]], cfg: SimConfig,
                           strategy: list[SimResult], draws: int, seed: int) -> dict | None:
    """The strategy's own signal rotated by a random offset inside each window: the same number of
    trades, sides and holding times, with the same stops, targets, sizing, costs and kill switches,
    but entries unrelated to what follows. None when the strategy made no trades.

    With structural stops the invalidation level is a price of its own moment, so it cannot move with
    the signal. What rotates is its distance from the decision close in ATR, which is placed again
    around the close and the ATR of the bar the signal lands on: the same stop geometry, random timing."""
    if not any(r.trades for r in strategy):
        return None
    rng = np.random.default_rng(seed)
    original = bars.side
    work = original.copy()
    distance = None
    if bars.invalidation is not None:
        with np.errstate(invalid="ignore", divide="ignore"):
            distance = original * (bars.close - bars.invalidation) / bars.atr
        shifted = replace(bars, side=work, invalidation=np.full_like(distance, np.nan))
    else:
        shifted = replace(bars, side=work)
    outcomes = []
    for _ in range(draws):
        for lo, hi in windows:
            offset = int(rng.integers(1, hi - lo))
            work[lo:hi] = np.roll(original[lo:hi], offset)
            if distance is not None:
                rotated = np.roll(distance[lo:hi], offset)
                shifted.invalidation[lo:hi] = bars.close[lo:hi] - work[lo:hi] * rotated * bars.atr[lo:hi]
        outcomes.append(compound(fold_returns(run_windows(shifted, windows, cfg), cfg.initial_equity)))
    returns = np.array(outcomes)
    return {
        "draws": draws,
        "median": float(np.median(returns)),
        "p05": float(np.percentile(returns, 5)),
        "p95": float(np.percentile(returns, 95)),
        "returns": returns.tolist(),
    }


def percentile_of(value: float, baseline_returns: list[float]) -> float:
    """Share of baseline outcomes the strategy beats."""
    return float(np.mean(np.array(baseline_returns) < value))


def hold_baseline(bars: Bars, windows: list[tuple[int, int]], cfg: SimConfig, net_exposure: float) -> float:
    """The strategy's average net exposure held through each window (long when it was net long, short
    when net short), entered at the open of the window's first tradable bar and closed at its last
    close, with one entry and one exit at market cost."""
    returns = []
    for lo, hi in windows:
        entry = lo
        if bars.tradable is not None:
            traded = np.flatnonzero(bars.tradable[lo:hi])
            entry = lo + int(traded[0]) if len(traded) else lo
        move = float(bars.close[hi - 1] / bars.open[entry] - 1.0)
        returns.append(net_exposure * move - abs(net_exposure) * 2 * cfg.costs.one_way_bps * BPS)
    return compound(returns)
