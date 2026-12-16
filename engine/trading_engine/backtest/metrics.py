"""Strategy-outcome metrics (layer 3 of trading-metrics) over the validation windows of a backtest."""
from __future__ import annotations

import math

import numpy as np
from scipy import stats

from .simulator import SimConfig, SimResult, Bars, simulate


def _clean(x: float) -> float | None:
    x = float(x)
    return x if math.isfinite(x) else None


def compound(returns: list[float]) -> float:
    return float(np.prod([1.0 + r for r in returns]) - 1.0)


def run_windows(bars: Bars, windows: list[tuple[int, int]], cfg: SimConfig) -> list[SimResult]:
    return [simulate(bars, lo, hi, cfg) for lo, hi in windows]


def fold_returns(results: list[SimResult], initial: float) -> list[float]:
    return [float(r.equity[-1] / initial - 1.0) for r in results]


def pooled_returns(results: list[SimResult], initial: float) -> np.ndarray:
    parts = []
    for r in results:
        curve = np.concatenate(([initial], r.equity))
        parts.append(curve[1:] / curve[:-1] - 1.0)
    return np.concatenate(parts)


def native_sharpe(returns: np.ndarray) -> float:
    if len(returns) < 2:
        return float("nan")
    std = float(returns.std(ddof=1))
    return float(returns.mean() / std) if std > 0 else float("nan")


def max_drawdown(results: list[SimResult], initial: float) -> float:
    worst = 0.0
    for r in results:
        curve = np.concatenate(([initial], r.equity))
        worst = max(worst, float((1.0 - curve / np.maximum.accumulate(curve)).max()))
    return worst


def summarize(results: list[SimResult], initial: float, bars_per_year: int) -> dict:
    folds = fold_returns(results, initial)
    returns = pooled_returns(results, initial)
    sharpe = native_sharpe(returns)
    trades = [t for r in results for t in r.trades]
    wins = [t.net for t in trades if t.net > 0]
    losses = [t.net for t in trades if t.net < 0]
    fees = sum(t.fees for t in trades)
    slippage = sum(t.slippage for t in trades)
    net = sum(t.net for t in trades)
    signed_exposure = np.concatenate([r.exposure for r in results]) if results else np.zeros(1)
    return {
        "net_return": compound(folds),
        "fold_returns": folds,
        "positive_fold_share": float(np.mean([f > 0 for f in folds])) if folds else 0.0,
        "sharpe_native": _clean(sharpe),
        "sharpe_annualized": _clean(sharpe * math.sqrt(bars_per_year)),
        "n_bars": int(len(returns)),
        "skewness": _clean(stats.skew(returns)) if len(returns) > 2 else None,
        "excess_kurtosis": _clean(stats.kurtosis(returns)) if len(returns) > 3 else None,
        "max_drawdown": max_drawdown(results, initial),
        "n_trades": len(trades),
        "hit_rate": _clean(len(wins) / len(trades)) if trades else None,
        "avg_win": _clean(np.mean(wins)) if wins else None,
        "avg_loss": _clean(np.mean(losses)) if losses else None,
        "expectancy": _clean(net / len(trades)) if trades else None,
        "gross_pnl": net + fees + slippage,
        "fees": fees,
        "slippage": slippage,
        "avg_exposure": float(np.mean(np.abs(signed_exposure))),
        "avg_net_exposure": float(np.mean(signed_exposure)),
        "skipped_min_lot": sum(r.skipped_min_lot for r in results),
        "skipped_invalid_stop": sum(r.skipped_invalid_stop for r in results),
        "halted": [r.halted for r in results if r.halted],
    }


def deflated_sharpe(summary: dict, trial_sharpes: list[float], n_trials: int, bars_per_year: int) -> dict:
    """Probability that the true Sharpe exceeds what the best of `n_trials` would show by chance
    (ml4t-diagnostic, ML4T ch16), from the statistics of `summarize`. Sharpes are per bar.

    The expected best Sharpe needs the variance of the trials' Sharpes. When the logged trials cannot
    give a positive one (a single finite Sharpe, or identical ones), the sampling variance of one
    Sharpe estimate, 1 / (bars - 1), stands in and the result says so."""
    from ml4t.diagnostic.evaluation.stats import deflated_sharpe_ratio_from_statistics

    n_trials = max(1, int(n_trials))
    variance = float(np.var(trial_sharpes, ddof=1)) if len(trial_sharpes) > 1 else 0.0
    source = "trials" if variance > 0 else "none"
    if n_trials > 1 and variance <= 0 and summary["n_bars"] > 1:
        variance, source = 1.0 / (summary["n_bars"] - 1), "sampling_variance"
    probability = None
    if summary["sharpe_native"] is not None and summary["n_bars"] >= 4:
        probability = _clean(deflated_sharpe_ratio_from_statistics(
            observed_sharpe=summary["sharpe_native"],
            n_samples=summary["n_bars"],
            n_trials=n_trials,
            variance_trials=variance,
            skewness=summary["skewness"] or 0.0,
            excess_kurtosis=summary["excess_kurtosis"] or 0.0,
            periods_per_year=bars_per_year,
        ).probability)
    return {"probability": probability, "n_trials": n_trials, "sharpe_variance": variance, "variance_source": source}
