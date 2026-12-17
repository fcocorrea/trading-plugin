"""Backtest of a rule-based strategy over the validation windows of an experiment.

The strategy lives in the experiment folder as strategy.py and defines
`signals(bars) -> DataFrame` with an integer column `side` (+1 long, -1 short, 0 flat): the position
wanted after the close of each bar. When the risk profile uses structural stops it also returns a
float column `invalidation`: on every row with a side, the price whose break invalidates the trade
(a swing low below the close for a long, a swing high above it for a short). It is checked where the
side starts; on the rows that hold it, it is read only if the engine re-enters after a stop or a
target, and a missing level or one the price has already crossed skips that re-entry. It must be causal, like
a feature family. Everything else (the fills, the stop beyond the invalidation level or at an ATR
multiple, the target, sizing, costs, kill switches, folds, baselines and the Deflated Sharpe) is done
here, the same way for every strategy, so results compare.

The sealed holdout is never read: data is loaded strictly before its start.
"""
from __future__ import annotations

import hashlib
import json
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import polars as pl

from .. import __version__, catalog, featureset, indicators, markets
from ..core.errors import TradingError, UnimplementedError
from ..data.load import load_bars
from ..experiment import Experiment, load_experiment
from ..risk import RiskProfile, load_risk_profile
from ..runlog import RunLog, backtest_trials, run_id
from . import analysis, metrics
from .simulator import Bars, ContractSpec, Costs, LadderLevel, SimConfig

STRATEGY_FILE = "strategy.py"
STATE_SPACE_SIDES = {"long_only": (0, 1), "short_only": (-1, 0), "long_short": (-1, 0, 1)}
OVERLAYS = ("trailing_stop", "partial_closes")
STOP_ACTIONS = ("stop_new", "unwind", "terminate")
SPEC_FIELDS = ("contract_size", "min_lot", "lot_step", "max_lot")
IDENTITY_SECTIONS = ("setup_version", "universe", "decision", "labels", "features", "evaluation", "costs", "mapping")
DEFAULT_CRITERIA = {
    "min_trades": 100,
    "min_positive_fold_share": 0.6,
    "min_cost_multiple": 2.0,
    "min_dsr": 0.95,
    "min_random_percentile": 0.95,
}
DEFAULT_DRAWS = 200
CAUSALITY_CUTS = featureset.CAUSALITY_CUTS


@dataclass
class BacktestReport:
    experiment: Experiment
    symbol: str
    run_id: str
    reused: bool
    result: dict
    warnings: list[str] = field(default_factory=list)


def _criteria(setup: dict) -> dict:
    custom = setup["evaluation"].get("criteria") or {}
    unknown = sorted(set(custom) - set(DEFAULT_CRITERIA))
    if unknown:
        raise TradingError(f"evaluation.criteria: unknown keys {unknown}; allowed {sorted(DEFAULT_CRITERIA)}")
    merged = {**DEFAULT_CRITERIA, **custom}
    for key, value in merged.items():
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
            raise TradingError(f"evaluation.criteria.{key} must be a non-negative number")
    return merged


def _costs(setup: dict) -> tuple[Costs, str]:
    costs = setup["costs"]
    model = costs["slippage_model"]
    if model == "quoted_half_spread":
        raise UnimplementedError("quoted_half_spread needs next_quote execution, which is not implemented yet")
    slippage = costs.get("slippage_bps")
    if isinstance(slippage, bool) or not isinstance(slippage, (int, float)) or slippage < 0:
        raise TradingError(
            f"costs.slippage_bps must be a non-negative number of bps for {model}: "
            "with estimated_half_spread it is the estimated half spread"
        )
    return Costs(float(costs["fee_maker_bps"]), float(costs["fee_taker_bps"]), float(slippage)), model


def _contract_spec(profile: RiskProfile, symbol: str) -> ContractSpec:
    spec = profile.account["symbols"].get(symbol)
    missing = [k for k in SPEC_FIELDS if not isinstance(spec, dict) or spec.get(k) is None]
    if missing:
        raise TradingError(
            f"risk_profile.yaml account.symbols.{symbol} lacks {missing}. Ask the user for the contract "
            "specification of this symbol on their platform or broker (contract size, minimum lot, lot step, "
            "maximum lot); it is never assumed."
        )
    return ContractSpec(*(float(spec[k]) for k in SPEC_FIELDS))


def _sim_config(setup: dict, profile: RiskProfile, symbol: str) -> tuple[SimConfig, list[str]]:
    for name in OVERLAYS:
        if profile.management[name]["enabled"]:
            raise UnimplementedError(
                f"trade_management.{name} is enabled in risk_profile.yaml, but the backtest does not simulate it "
                "yet. Disable it, or wait for it to be implemented"
            )
    costs, model = _costs(setup)
    warnings = []
    leverage = profile.account.get("leverage")
    if leverage is None:
        warnings.append("account.leverage is not set: margin is not checked and notional is limited only by max_position_pct")
    if model == "estimated_half_spread":
        warnings.append(f"slippage is an estimate of {costs.slippage_bps} bps per fill, not an observed spread")
    ladder = tuple(LadderLevel(level["drawdown_pct"] / 100.0, level["action"])
                   for level in profile.kill_switch["drawdown_ladder"])
    streak = profile.kill_switch["consecutive_losses"]
    break_even = profile.management.get("break_even") or {}
    be_enabled = bool(break_even.get("enabled"))
    structural = profile.structural
    cfg = SimConfig(
        initial_equity=profile.initial_balance_usd,
        risk_per_trade=profile.risk_per_trade_pct / 100.0,
        max_position=profile.limits["max_position_pct"] / 100.0,
        stop_atr=profile.stop_atr,
        take_profit_atr=profile.take_profit_atr,
        spec=_contract_spec(profile, symbol),
        costs=costs,
        leverage=float(leverage) if leverage else None,
        loss_streak=int(streak["losses"]),
        pause_us=int(profile.pause.total_seconds() * 1_000_000),
        ladder=ladder,
        break_even_trigger_atr=float(break_even["trigger_atr"]) if be_enabled and not structural else None,
        break_even_offset_atr=float(break_even.get("offset_atr", 0.0)) if be_enabled else 0.0,
        structural_buffer_atr=profile.stop_buffer_atr,
        reward_risk=profile.reward_risk if structural else None,
        break_even_trigger_r=float(break_even["trigger_r"]) if be_enabled and structural else None,
    )
    return cfg, warnings


def _tradable(bars: pl.DataFrame, rules, cadence_us: int) -> np.ndarray:
    """Bars whose open is a real price: the bar traded and the market session is open at its open
    (bars are stamped with their close, so a bar opens one cadence earlier)."""
    traded = (bars["volume"] > 0).to_numpy()
    opens_us = bars["ts"].dt.epoch("us").to_numpy() - cadence_us
    return np.array([bool(t) and rules.is_tradable(int(o)) for t, o in zip(traded, opens_us)], dtype=bool)


@dataclass(frozen=True)
class _Signal:
    side: np.ndarray
    invalidation: np.ndarray | None   # read only with structural stops; NaN on rows without a side
    returns_invalidation: bool


def _side_column(out: pl.DataFrame, allowed: tuple[int, ...]) -> np.ndarray:
    column = out["side"].fill_null(0)
    if not column.dtype.is_numeric():
        raise TradingError(f"{STRATEGY_FILE}: 'side' must be numeric, not {column.dtype}")
    values = column.cast(pl.Float64).to_numpy()
    if not np.all(np.isfinite(values)) or not np.all(values == np.round(values)):
        raise TradingError(f"{STRATEGY_FILE}: 'side' must hold whole numbers (-1, 0, 1), without NaN or fractions")
    side = values.astype(np.int64)
    bad = sorted(set(side.tolist()) - set(allowed))
    if bad:
        raise TradingError(f"{STRATEGY_FILE}: side values {bad} are outside the allowed {allowed} for this state space")
    return side.astype(np.int8)


def _invalidation_column(out: pl.DataFrame, bars: pl.DataFrame, side: np.ndarray) -> np.ndarray:
    if "invalidation" not in out.columns:
        raise TradingError(
            f"{STRATEGY_FILE}: risk_profile.yaml uses structural stops, so signals must also return an "
            "'invalidation' column: on every row with a side, the price whose break invalidates the trade "
            "(below the close for a long, above it for a short, where the side starts)"
        )
    column = out["invalidation"]
    if not column.dtype.is_numeric():
        raise TradingError(f"{STRATEGY_FILE}: 'invalidation' must be numeric, not {column.dtype}")
    level = column.cast(pl.Float64).fill_null(float("nan")).to_numpy().copy()
    close = bars["close"].to_numpy()
    active = side != 0
    opening = active & (side != np.concatenate(([0], side[:-1])))
    with np.errstate(invalid="ignore"):
        valid = np.isfinite(level) & (level > 0) & (side * (close - level) > 0)
    wrong = np.flatnonzero(opening & ~valid)
    if len(wrong):
        t = int(wrong[0])
        raise TradingError(
            f"{STRATEGY_FILE}: at {bars['ts'][t]} the side turns {int(side[t])} with close {close[t]} and invalidation "
            f"{level[t]}: it must be a positive price below the close for a long and above it for a short "
            f"({len(wrong)} rows like this)"
        )
    level[~active] = np.nan
    return level


def _signal(module, bars: pl.DataFrame, allowed: tuple[int, ...], structural: bool) -> _Signal:
    try:
        out = module.signals(bars)
    except Exception as e:  # noqa: BLE001 - user code
        raise TradingError(f"{STRATEGY_FILE}: signals failed: {type(e).__name__}: {e}") from e
    if not isinstance(out, pl.DataFrame) or "side" not in out.columns or out.height != bars.height:
        raise TradingError(f"{STRATEGY_FILE}: signals must return a DataFrame with a 'side' column and one row per bar")
    side = _side_column(out, allowed)
    invalidation = _invalidation_column(out, bars, side) if structural else None
    return _Signal(side, invalidation, "invalidation" in out.columns)


def _check_causality(module, bars: pl.DataFrame, allowed: tuple[int, ...], full: _Signal, structural: bool) -> None:
    for fraction in CAUSALITY_CUTS:
        cut = int(bars.height * fraction)
        if cut < 2:
            continue
        truncated = _signal(module, bars.head(cut), allowed, structural)
        same = np.array_equal(full.side[:cut], truncated.side) and (
            not structural or np.array_equal(full.invalidation[:cut], truncated.invalidation, equal_nan=True))
        if not same:
            raise featureset.LookAheadError(
                f"{STRATEGY_FILE}: the signal changes when data after {bars['ts'][cut - 1]} is removed: "
                "it reads the future"
            )


def _windows(exp: Experiment, ts_us: np.ndarray) -> tuple[list[tuple[int, int]], str]:
    primary = next(label for label in exp.labels if label.primary)
    windows = []
    for i, fold in enumerate(exp.folds_by_label[primary.name], 1):
        lo = int(np.searchsorted(ts_us, int(fold.val_start.timestamp() * 1_000_000), side="left"))
        hi = int(np.searchsorted(ts_us, int(fold.val_end.timestamp() * 1_000_000), side="right"))
        if hi - lo < 2:
            raise TradingError(f"fold {i}: {hi - lo} bars in its validation window. Check data coverage.")
        windows.append((lo, hi))
    return windows, primary.name


def _identity(exp: Experiment, profile: RiskProfile, fingerprint: dict) -> dict:
    """What changes the simulation. Thresholds (`evaluation.criteria`) and the number of baseline draws
    do not: changing them must not count as another trial."""
    setup = {k: exp.setup[k] for k in IDENTITY_SECTIONS}
    setup["evaluation"] = {k: v for k, v in setup["evaluation"].items() if k != "criteria"}
    return {
        "engine": __version__,
        "kind": "backtest",
        "setup": setup,
        "strategy_sha256": hashlib.sha256((exp.path / STRATEGY_FILE).read_bytes()).hexdigest(),
        "features_sha256": featureset.module_digest(exp.path),
        "risk": profile.raw,
        "data": fingerprint,
    }


def _assess(result: dict, trials: list[dict], criteria: dict, ladder_stop: float, one_way_bps: float) -> None:
    """Deflated Sharpe with the accumulated trials, and the profitability checks. Fills `result`."""
    s = result["summary"]
    sharpes = [t["sharpe_native"] for t in trials if t["sharpe_native"] is not None]
    deflated = metrics.deflated_sharpe(s, sharpes, len(trials), result["bars_per_year"])
    dsr = deflated["probability"]
    result["trials"] = {"count": deflated["n_trials"], "sharpe_variance": deflated["sharpe_variance"],
                        "variance_source": deflated["variance_source"]}
    result["deflated_sharpe"] = dsr
    be = result["break_even_cost_bps"]
    result["cost_multiple"] = (
        None if be is None else 0.0 if be <= 0 else float("inf") if one_way_bps <= 0 else be / one_way_bps
    )
    baseline = result["random_baseline"]
    checks = {
        "net_return_positive": s["net_return"] > 0,
        "min_trades": s["n_trades"] >= criteria["min_trades"],
        "positive_folds": s["positive_fold_share"] >= criteria["min_positive_fold_share"],
        "survives_cost_multiple": be is None or (be > 0 and be >= criteria["min_cost_multiple"] * one_way_bps),
        "deflated_sharpe": dsr is not None and dsr >= criteria["min_dsr"],
        "drawdown_within_ladder": s["max_drawdown"] < ladder_stop,
        "beats_random_timing": baseline is not None and baseline["percentile"] >= criteria["min_random_percentile"],
    }
    result["criteria"] = {"thresholds": criteria, "checks": checks, "all_met": all(checks.values())}


def run_backtest(path: str | Path, *, rerun: bool = False, draws: int = DEFAULT_DRAWS,
                 progress: Callable[[str], None] = print) -> BacktestReport:
    if draws < 1:
        raise TradingError("draws must be at least 1")
    exp = load_experiment(path)
    setup = exp.setup
    universe, decision = setup["universe"], setup["decision"]
    if len(universe["symbols"]) != 1:
        raise UnimplementedError("the backtest simulates one symbol per experiment; this setup declares several")
    symbol = str(universe["symbols"][0])
    if decision["execution_delay"] != "next_bar_open":
        raise UnimplementedError("the backtest supports execution_delay: next_bar_open only")
    allowed = STATE_SPACE_SIDES[setup["mapping"]["position_state_space"]]
    criteria = _criteria(setup)
    profile = load_risk_profile()
    cfg, warnings = _sim_config(setup, profile, symbol)
    module = featureset.load_module(exp.path, STRATEGY_FILE)
    if not callable(getattr(module, "signals", None)):
        raise TradingError(f"{STRATEGY_FILE} must define signals(bars) returning a DataFrame with a 'side' column")

    res = catalog.resolve(symbol, requires=universe["requires"])
    progress(f"loading data [{exp.data_start:%Y-%m-%d}, {exp.holdout[0]:%Y-%m-%d}) - the holdout stays sealed")
    bars_df, days, _ = load_bars(res, exp.data_start, exp.holdout[0], decision["bar_type"], exp.cadence)
    structural = profile.structural
    signal = _signal(module, bars_df, allowed, structural)
    _check_causality(module, bars_df, allowed, signal, structural)
    if signal.returns_invalidation and not structural:
        warnings.append("signals returns an 'invalidation' column, but risk_profile.yaml uses ATR stops: it is ignored")
    ts_us = bars_df["ts"].dt.epoch("us").to_numpy()
    market_cfg = catalog.load_markets()[universe["market"]]
    tradable = _tradable(bars_df, markets.build_rules(market_cfg, setup["costs"]),
                         int(exp.cadence.total_seconds() * 1_000_000))
    atr = indicators.atr(bars_df, int(profile.raw["volatility"]["period"])).fill_null(float("nan")).to_numpy()
    bars = Bars(ts_us, *(bars_df[c].to_numpy() for c in ("open", "high", "low", "close")), atr, signal.side, tradable,
                signal.invalidation)
    windows, label = _windows(exp, ts_us)
    untradable = sum(int((~tradable[lo:hi]).sum()) for lo, hi in windows)
    if untradable:
        warnings.append(f"{untradable} bars of the validation windows did not trade or fall outside the "
                        f"{market_cfg.get('session')} session: no order fills on them, pending ones wait "
                        "for the next bar that trades")
    timeframe = catalog.load_timeframes()[str(decision["cadence"])]
    bars_per_year = int(
        (market_cfg.get("bars_per_year") or {}).get(str(decision["cadence"]), timeframe["bars_per_year"])
    )
    ladder_stop = min((lv.drawdown for lv in cfg.ladder if lv.action in STOP_ACTIONS))

    fingerprint = {symbol: {"days": len(days), "first": days[0]["day"], "last": days[-1]["day"],
                            "sha256": hashlib.sha256("".join(d["raw_sha256"] for d in days).encode()).hexdigest()}}
    identity = _identity(exp, profile, fingerprint)
    rid = run_id(identity)
    log = RunLog(exp.path)
    meta = {"strategy_id": exp.strategy_id, "setup_version": setup["setup_version"], "symbol": symbol,
            "period_start": exp.data_start.isoformat(), "period_end": exp.holdout[0].isoformat()}
    root = exp.path.parent
    existing = log.get_backtest(rid)
    warnings += list(exp.warnings)
    warnings.append("take-profit fills assume a resting limit order is filled when the price touches the target: "
                    "queue position is not modeled, which favors the result")

    stored = json.loads(existing["result_json"]) if existing is not None and existing["status"] == "ok" else None
    if stored is not None and not rerun and stored.get("draws") == draws:
        result = stored
        reused = True
        progress(f"reused backtest {rid}; the Deflated Sharpe uses the trials logged now")
    else:
        reused = False
        try:
            progress(f"simulating {len(windows)} validation windows of {label}")
            base = metrics.run_windows(bars, windows, cfg)
            summary = metrics.summarize(base, cfg.initial_equity, bars_per_year)
            progress(f"cost sweep and break-even over {len(setup['costs']['sensitivity_bps'])} levels")
            sweep = analysis.cost_sweep(bars, windows, cfg, setup["costs"]["sensitivity_bps"])
            break_even = analysis.break_even_cost_bps(bars, windows, cfg)
            progress(f"random-timing baseline, {draws} draws")
            seed = int(rid, 16) % (2**32)
            baseline = analysis.random_timing_baseline(bars, windows, cfg, base, draws, seed)
            if baseline is not None:
                baseline["percentile"] = analysis.percentile_of(summary["net_return"], baseline["returns"])
                baseline = {k: v for k, v in baseline.items() if k != "returns"}
            result = {
                "label_folds": label, "bars_per_year": bars_per_year, "windows": len(windows), "draws": draws,
                "initial_equity": cfg.initial_equity, "one_way_bps_assumed": cfg.costs.one_way_bps,
                "summary": summary, "cost_sweep": sweep, "break_even_cost_bps": break_even,
                "random_baseline": baseline,
                "hold_baseline_return": analysis.hold_baseline(bars, windows, cfg, summary["avg_net_exposure"]),
            }
            log.record_backtest(rid, meta, identity, "ok", sharpe_native=summary["sharpe_native"], result=result)
        except Exception as e:  # noqa: BLE001 - every failed backtest is a logged trial, not a crash
            log.record_backtest(rid, meta, identity, "failed", error=f"{type(e).__name__}: {e}")
            raise
    trials = backtest_trials(root, symbol, meta["period_start"], meta["period_end"])
    _assess(result, trials, criteria, ladder_stop, cfg.costs.one_way_bps)
    result["warnings"] = warnings
    log.record_backtest(rid, meta, identity, "ok", sharpe_native=result["summary"]["sharpe_native"], result=result)
    return BacktestReport(exp, symbol, rid, reused, result, warnings)
