"""Engine CLI. The OpenCode commands (.opencode/commands/trading/*.md) call these functions through bin/trading-engine."""
from __future__ import annotations

import argparse
import datetime as dt
import sys
from pathlib import Path

from . import __version__, catalog
from .core.errors import TradingError
from .core.timeutil import days_between
from .data import store
from .data.ingest import ingest
from .experiment import load_experiment

IC_MODE_ABBR = {"time_series": "ts", "cross_sectional": "xs"}
PENDING = {
    "compare": "run comparison",
}


def _date(s: str) -> dt.date:
    try:
        return dt.date.fromisoformat(s)
    except ValueError as e:
        raise TradingError(f"invalid date '{s}', use YYYY-MM-DD") from e


def _ts(d: dt.datetime) -> str:
    return d.strftime("%Y-%m-%d %H:%M")


def _duration(td: dt.timedelta) -> str:
    minutes = int(td.total_seconds() // 60)
    if minutes % 1440 == 0:
        return f"{minutes // 1440}D"
    if minutes % 60 == 0:
        return f"{minutes // 60}h"
    return f"{minutes}min"


def cmd_sources(_args) -> int:
    print(f"{'id':<20}{'status':<18}{'trades':<8}{'quotes':<8}{'volume':<10}{'aggr_side':<10}")
    for sid, cfg in catalog.load_sources().items():
        c = cfg.get("capabilities", {})
        print(f"{sid:<20}{str(cfg.get('status', '?')):<18}{str(c.get('trades')):<8}"
              f"{str(c.get('quotes')):<8}{str(c.get('volume_unit')):<10}{str(c.get('aggressor_side')):<10}")
    return 0


def cmd_markets(_args) -> int:
    print(f"{'id':<20}{'status':<18}{'implementation':<18}{'session':<18}")
    for mid, cfg in catalog.load_markets().items():
        print(f"{mid:<20}{str(cfg.get('status')):<18}{str(cfg.get('implementation')):<18}"
              f"{str(cfg.get('session')):<18}")
    return 0


def cmd_assets(_args) -> int:
    assets = catalog.load_assets()
    if not assets:
        print("no assets declared: add them to the workspace catalog/assets.yaml (/trading/add-asset)")
        return 0
    print(f"{'symbol':<12}{'market':<18}{'source':<20}streams")
    for sym, cfg in assets.items():
        print(f"{sym:<12}{str(cfg.get('market')):<18}{str(cfg.get('source')):<20}"
              f"{','.join(cfg.get('streams', []))}")
    return 0


def cmd_fetch(args) -> int:
    summary = ingest(args.symbol, _date(args.start), _date(args.end), stream=args.stream, keep_raw=args.keep_raw)
    print(f"{args.symbol} {args.stream}: ok={len(summary['ok'])} "
          f"cached={len(summary['cached'])} failed={len(summary['failed'])}")
    for d in summary["ok"]:
        if d["warnings"]:
            print(f"  warning {d['day']}: {'; '.join(d['warnings'])}")
    for f in summary["failed"]:
        print(f"  FAILED {f['day']}: {f['error']}")
    return 1 if summary["failed"] else 0


def cmd_check_data(args) -> int:
    res = catalog.resolve(args.symbol)
    mp = store.manifest_path(res.source_id, res.market_id, args.symbol, args.stream)
    by_day: dict = {}
    for e in store.read_manifest(mp):  # the last entry for a day wins
        if store.day_path(res.source_id, res.market_id, args.symbol, args.stream, _date(e["day"])).exists():
            by_day[e["day"]] = e
    if not by_day:
        print(f"no data for {args.symbol} {args.stream}: the manifest has no day with a Parquet file ({mp})")
        return 0
    days = sorted(by_day)
    rows = sum(e["rows"] for e in by_day.values())
    expected = [d.isoformat() for d in days_between(_date(days[0]), _date(days[-1]))]
    missing = [d for d in expected if d not in by_day]
    ticks = sum(e.get("trades", 0) for e in by_day.values())
    ticks_note = f" ticks={ticks}" if args.stream == "bars_1m" else ""
    print(f"{args.symbol} {args.stream}: {days[0]} .. {days[-1]} | days={len(days)} rows={rows}{ticks_note}")
    if missing:
        print(f"missing days: {len(missing)} (first: {missing[:5]})")
    warned = [d for d in days if by_day[d].get("warnings")]
    for d in warned[:10]:
        print(f"  warning {d}: {'; '.join(by_day[d]['warnings'])}")
    return 0


def cmd_check_experiment(args) -> int:
    exp = load_experiment(args.path)
    setup = exp.setup
    universe, decision = setup["universe"], setup["decision"]
    print(f"OK {exp.strategy_id} {setup['setup_version']}: {len(universe['symbols'])} symbols on "
          f"{universe['market']}, cadence {decision['cadence']}, requires {universe['requires']}")
    print(f"data from {exp.data_start:%Y-%m-%d} | sealed holdout [{exp.holdout[0]:%Y-%m-%d}, "
          f"{exp.holdout[1]:%Y-%m-%d}) - do not evaluate until the pipeline is frozen")
    for label in exp.labels:
        tag = " (primary)" if label.primary else ""
        print(f"label {label.name}{tag}: horizon {_duration(label.horizon)}, purge {_duration(label.horizon)}, "
              f"trials {exp.trials_by_label[label.name]}")
        for i, f in enumerate(exp.folds_by_label[label.name], 1):
            print(f"  fold {i}: train [{_ts(f.train_start)}, {_ts(f.train_end)}) "
                  f"val [{_ts(f.val_start)}, {_ts(f.val_end)})")
    fits = sum(exp.trials_by_label[name] * len(folds) for name, folds in exp.folds_by_label.items())
    print(f"search accounting: {exp.total_trials} trials across {len(exp.labels)} labels "
          f"({fits} fits); all of them count for the Deflated Sharpe")
    for w in exp.warnings:
        print(f"warning: {w}")
    return 0


def _fmt(value, spec: str) -> str:
    return "-" if value is None or value != value else format(value, spec)


def cmd_run(args) -> int:
    from .runner import run_experiment  # deferred import: only this command needs the research stack

    report = run_experiment(
        args.path, labels=args.label or None, configs=args.config or None, rerun=args.rerun,
        progress=lambda msg: print(f"  {msg}", flush=True),
    )
    exp = report.experiment
    print()
    print(f"{exp.strategy_id} {exp.setup['setup_version']} - out-of-sample diagnostics across walk-forward folds")
    for label, dropped in report.dropped_rows.items():
        if dropped:
            print(f"{label}: {dropped} rows dropped for warm-up or missing labels")
    header = f"{'label':<14}{'family':<10}{'config':<22}{'run':<14}{'IC mode':<16}{'mean IC':>9}{'HAC t':>8}{'p':>8}{'IC>0':>7}"
    print(header)
    print("-" * len(header))
    failed = 0
    for t in report.trials:
        if t.status != "ok":
            failed += 1
            print(f"{t.label:<14}{t.model_family:<10}{t.config_name:<22}{t.run_id:<14}FAILED  {t.error}")
            continue
        s = t.signal
        mode = f"{IC_MODE_ABBR[s['mode']]}/{s['period']}"
        reused = " (reused)" if t.reused else ""
        print(f"{t.label:<14}{t.model_family:<10}{t.config_name:<22}{t.run_id:<14}{mode:<16}"
              f"{_fmt(s['mean_ic'], '.4f'):>9}{_fmt(s['t_stat'], '.2f'):>8}{_fmt(s['p_value'], '.3f'):>8}"
              f"{_fmt(s['positive_share'], '.0%'):>7}{reused}")
    print()
    print(f"{len(report.trials)} trials this invocation ({failed} failed); every one is in run_log/ and counts "
          "for the Deflated Sharpe. The sealed holdout was not read.")
    for w in exp.warnings:
        print(f"warning: {w}")
    print("IC mode: ts = time series per symbol and period, xs = cross-sectional per timestamp.")
    print("Signal before strategy: a baseline whose HAC interval includes zero does not justify climbing the model ladder.")
    return 1 if failed else 0


def _pct(value, signed: bool = False) -> str:
    return "-" if value is None or value != value else format(value, "+.2%" if signed else ".2%")


def cmd_backtest(args) -> int:
    from .backtest.runner import run_backtest  # deferred import: only this command needs the research stack

    report = run_backtest(args.path, rerun=args.rerun, draws=args.draws,
                          progress=lambda msg: print(f"  {msg}", flush=True))
    r, s = report.result, report.result["summary"]
    exp = report.experiment
    print()
    print(f"{exp.strategy_id} {exp.setup['setup_version']} - backtest on {report.symbol}, {r['windows']} validation "
          f"windows (folds of {r['label_folds']}); the sealed holdout was not read. Run {report.run_id}")
    print(f"net return, folds compounded: {_pct(s['net_return'], True)} | per fold: "
          + ", ".join(_pct(f, True) for f in s["fold_returns"]))
    print(f"trades {s['n_trades']} | hit rate {_pct(s['hit_rate'])} | expectancy {_fmt(s['expectancy'], '.4f')} | "
          f"avg win {_fmt(s['avg_win'], '.4f')} / avg loss {_fmt(s['avg_loss'], '.4f')} | "
          f"skipped by minimum lot {s['skipped_min_lot']}"
          + (f" | skipped for an unusable stop (non-positive, missing, or gapped through at the open) "
             f"{s['skipped_invalid_stop']}" if s["skipped_invalid_stop"] else ""))
    print(f"Sharpe (annualized) {_fmt(s['sharpe_annualized'], '.2f')} | max drawdown {_pct(s['max_drawdown'])} | "
          f"average exposure {_pct(s['avg_exposure'])} (net {_pct(s['avg_net_exposure'], True)})"
          + (f" | halted: {s['halted']}" if s["halted"] else ""))
    print(f"costs: fees {s['fees']:.4f} + slippage {s['slippage']:.4f} on gross {s['gross_pnl']:.4f}; "
          f"assumed one-way cost {r['one_way_bps_assumed']:.2f} bps")
    print("cost sweep (one-way bps, same mix of fees and slippage): "
          + " | ".join(f"{c['one_way_bps']:g}: {_pct(c['net_return'], True)}" for c in r["cost_sweep"]))
    be, multiple = r["break_even_cost_bps"], r["cost_multiple"]
    print("break-even cost: " + ("above the 1000 bps cap" if be is None else
          f"{be:.2f} bps ({'-' if multiple is None else format(multiple, '.1f')}x the assumed cost)"))
    base = r["random_baseline"]
    print("same signal at random timing, same exits: " + (
        "not computable (the strategy made no trades)" if base is None else
        f"the strategy beats {base['percentile']:.0%} of {base['draws']} draws (median {_pct(base['median'], True)}, "
        f"5-95%: {_pct(base['p05'], True)} to {_pct(base['p95'], True)})"))
    print(f"hold the same net exposure: {_pct(r['hold_baseline_return'], True)}")
    print(f"Deflated Sharpe: {_fmt(r['deflated_sharpe'], '.3f')} with {r['trials']['count']} trials logged on "
          f"{report.symbol} over this period, across the workspace")
    for name, ok in r["criteria"]["checks"].items():
        print(f"  [{'ok' if ok else 'NO'}] {name}")
    print("verdict: " + ("candidate - every criterion is met. Review it with bias-reviewer; the holdout stays sealed "
                         "until you ask" if r["criteria"]["all_met"] else "not profitable under the criteria"))
    for w in report.warnings:
        print(f"warning: {w}")
    return 0


def cmd_test(args) -> int:
    """Runs the experiment's test files in this interpreter, where trading_engine is importable. No
    bytecode or pytest cache is written into the experiment folder."""
    folder = Path(args.path)
    if not folder.is_dir():
        raise TradingError(f"{folder} is not an experiment folder")
    tests = sorted(str(p) for p in folder.glob("test_*.py"))
    if not tests:
        raise TradingError(f"{folder} has no test_*.py: write test_strategy.py first (strategy-discovery skill)")
    try:
        import pytest
    except ImportError as e:
        raise TradingError("pytest is not installed in the engine's environment: run /trading:setup") from e
    writes_bytecode = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        return int(pytest.main(["-q", "-p", "no:cacheprovider", "--import-mode=importlib", *tests]))
    finally:
        sys.dont_write_bytecode = writes_bytecode


def cmd_check_risk(args) -> int:
    from .risk import LABEL_FIELDS, load_risk_profile

    profile = load_risk_profile(args.path)
    account, limits, tm = profile.account, profile.limits, profile.management
    streak = profile.kill_switch["consecutive_losses"]
    rr = limits["reward_risk"]
    labels = " ".join(str(account[k]) for k in LABEL_FIELDS if account.get(k))
    print(f"OK {profile.path}")
    print(f"account: {labels + ', ' if labels else ''}"
          f"{account['initial_balance']} {account['currency']} = {profile.initial_balance_usd:.2f} USD")
    print(f"risk per trade: {profile.risk_per_trade_pct}% of equity (limit {limits['max_risk_per_trade_pct']}%), "
          f"total open risk <= {limits['max_total_risk_pct']}%, one position <= {limits['max_position_pct']}% of equity")
    if profile.structural:
        print(f"stop-loss structural: {profile.stop_buffer_atr} ATR beyond the strategy's invalidation level | "
              f"take-profit {profile.reward_risk:g} x the entry-to-stop distance (allowed {rr['min']}-{rr['max']})")
    else:
        print(f"stop-loss {profile.stop_atr} ATR | take-profit {profile.take_profit_atr} ATR | "
              f"reward/risk {profile.reward_risk:.2f} (allowed {rr['min']}-{rr['max']})")
    print(f"ATR({profile.raw['volatility']['period']}) at entry, fixed for the life of the trade")
    print(f"kill switch: pause {streak['pause']} after {streak['losses']} consecutive losing trades; drawdown ladder "
          + ", ".join(f"{lvl['drawdown_pct']}% {lvl['action']}" for lvl in profile.kill_switch["drawdown_ladder"]))
    for name in ("trailing_stop", "break_even", "partial_closes"):
        print(f"{name}: {'enabled' if tm[name]['enabled'] else 'disabled'}")
    for warning in profile.warnings:
        print(f"warning: {warning}")
    return 0


def cmd_record(args) -> int:
    from .data.recorder import run as run_recorder  # deferred import: only this command needs websockets

    run_recorder([s.strip() for s in args.symbols.split(",") if s.strip()])
    return 0


def cmd_root(args) -> int:
    """Prints the plugin root, so commands can reach templates/ and catalog/ in any shell."""
    from .core.paths import plugin_root

    print(plugin_root())
    return 0


def cmd_pending(args) -> int:
    print(f"pending: '{args.name}' is not implemented yet ({PENDING[args.name]}).", file=sys.stderr)
    return 2


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="trading-engine", description="Multi-market engine of the trading plugin")
    p.add_argument("--version", action="version", version=__version__)
    sub = p.add_subparsers(dest="command", required=True)

    sub.add_parser("sources", help="data sources and capabilities").set_defaults(func=cmd_sources)
    sub.add_parser("markets", help="market profiles").set_defaults(func=cmd_markets)
    sub.add_parser("assets", help="catalog assets").set_defaults(func=cmd_assets)
    sub.add_parser("root", help="absolute path of the plugin (templates, catalog, engine)").set_defaults(func=cmd_root)

    f = sub.add_parser("fetch", help="download and validate data (both dates inclusive)")
    f.add_argument("symbol")
    f.add_argument("--start", required=True)
    f.add_argument("--end", required=True)
    f.add_argument("--stream", choices=["trades", "quotes", "bars_1m"], default="trades",
                   help="bars_1m stores one-minute bars (with their tick count) instead of the trades")
    f.add_argument("--keep-raw", action="store_true", help="with bars_1m, keep the downloaded raw file")
    f.set_defaults(func=cmd_fetch)

    c = sub.add_parser("check-data", help="coverage and warnings of stored data")
    c.add_argument("symbol")
    c.add_argument("--stream", choices=["trades", "quotes", "bars_1m"], default="trades")
    c.set_defaults(func=cmd_check_data)

    e = sub.add_parser("check-experiment", help="validate an experiment and print its fold plan")
    e.add_argument("path", help="experiment folder (or its setup.yaml)")
    e.set_defaults(func=cmd_check_experiment)

    rn = sub.add_parser("run", help="train the model menus walk-forward and report model and signal diagnostics")
    rn.add_argument("path", help="experiment folder")
    rn.add_argument("--label", action="append", help="only this label (repeatable)")
    rn.add_argument("--config", action="append", help="only this model config name (repeatable)")
    rn.add_argument("--rerun", action="store_true", help="train again even if an identical run exists")
    rn.set_defaults(func=cmd_run)

    bt = sub.add_parser("backtest", help="backtest the experiment's strategy.py over its validation windows")
    bt.add_argument("path", help="experiment folder")
    bt.add_argument("--rerun", action="store_true", help="simulate again even if an identical backtest exists")
    bt.add_argument("--draws", type=int, default=200, help="random-timing baseline draws (default 200)")
    bt.set_defaults(func=cmd_backtest)

    ts = sub.add_parser("test", help="run the tests of an experiment (its test_*.py) with the engine's interpreter")
    ts.add_argument("path", help="experiment folder")
    ts.set_defaults(func=cmd_test)

    k = sub.add_parser("check-risk", help="validate the personal risk profile of the workspace")
    k.add_argument("path", nargs="?", help="risk_profile.yaml (default: <workspace>/risk_profile.yaml)")
    k.set_defaults(func=cmd_check_risk)

    r = sub.add_parser("record", help="record live bookTicker")
    r.add_argument("--symbols", required=True, help="comma-separated symbols, without spaces")
    r.set_defaults(func=cmd_record)

    for name in PENDING:
        pp = sub.add_parser(name, help=f"pending: {PENDING[name]}")
        pp.add_argument("path", nargs="?")  # accepts the experiment path even though it is unused for now
        pp.set_defaults(func=cmd_pending, name=name)
    return p


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return int(args.func(args) or 0)
    except TradingError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1
