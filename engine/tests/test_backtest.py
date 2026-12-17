import sqlite3
from datetime import date
from pathlib import Path

import pytest
import yaml

from helpers import write_assets, write_experiment, write_market
from trading_engine.backtest.runner import run_backtest
from trading_engine.cli import main
from trading_engine.core.errors import TradingError, UnimplementedError
from trading_engine.featureset import LookAheadError

SYMBOL = "TESTA"
DATA_START, HOLDOUT = date(2024, 1, 1), date(2024, 3, 1)
RISK_TEMPLATE = Path(__file__).resolve().parents[2] / "templates" / "workspace" / "risk_profile.yaml"
SPEC = {"contract_size": 1.0, "min_lot": 0.01, "lot_step": 0.01, "max_lot": 1000.0,
        "swap_long": 0.0, "swap_short": 0.0}
quiet = lambda _msg: None  # noqa: E731

FLOW_STRATEGY = '''
import polars as pl


def signals(bars):
    imbalance = ((pl.col("buy_volume") - pl.col("sell_volume")) / pl.col("volume")).fill_nan(0.0)
    side = pl.when(imbalance > {threshold}).then(1).when(imbalance < -{threshold}).then(-1).otherwise(0)
    return bars.select(side.alias("side"))
'''
LOOKAHEAD_STRATEGY = '''
import polars as pl


def signals(bars):
    up = pl.col("close").shift(-1) > pl.col("close")
    return bars.select(pl.when(up).then(1).otherwise(0).alias("side"))
'''
SHORTING_STRATEGY = '''
import polars as pl


def signals(bars):
    return bars.with_columns(pl.lit(-1).alias("side")).select("side")
'''


def _edit_yaml(path: Path, edit) -> None:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    edit(data)
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")


def _risk_profile(workspace: Path, *, spec: bool = True, edit=None) -> None:
    target = workspace / "risk_profile.yaml"
    target.write_text(RISK_TEMPLATE.read_text(encoding="utf-8"), encoding="utf-8")

    def apply(data):
        if spec:
            data["account"]["symbols"] = {SYMBOL: dict(SPEC)}
        if edit:
            edit(data)

    _edit_yaml(target, apply)


def _experiment(workspace: Path, name: str = "flow", *, strategy: str | None = None, threshold: float = 0.2,
                setup_edit=None) -> Path:
    exp_dir = write_experiment(workspace / "experiments" / name, [SYMBOL])
    (exp_dir / "strategy.py").write_text(
        strategy if strategy is not None else FLOW_STRATEGY.format(threshold=threshold), encoding="utf-8")

    def apply(setup):
        setup["costs"]["slippage_bps"] = 1.0
        if setup_edit:
            setup_edit(setup)

    _edit_yaml(exp_dir / "setup.yaml", apply)
    return exp_dir


@pytest.fixture
def planted(isolated_env):
    write_assets(isolated_env, [SYMBOL])
    write_market([SYMBOL], DATA_START, HOLDOUT, beta=0.01)
    _risk_profile(isolated_env)
    return isolated_env


def _rows(exp_dir: Path) -> list[sqlite3.Row]:
    db = sqlite3.connect(exp_dir / "run_log" / "registry.db")
    db.row_factory = sqlite3.Row
    try:
        return db.execute("SELECT * FROM backtests").fetchall()
    finally:
        db.close()


def test_planted_signal_is_found_after_costs_and_logged(planted):
    exp_dir = _experiment(planted)
    report = run_backtest(exp_dir, draws=40, progress=quiet)
    r, s = report.result, report.result["summary"]

    assert s["n_trades"] > 50
    assert s["net_return"] > 0
    assert s["positive_fold_share"] >= 2 / 3
    assert r["random_baseline"]["percentile"] > 0.9
    assert r["cost_sweep"][0]["net_return"] >= r["cost_sweep"][-1]["net_return"]
    assert r["break_even_cost_bps"] is None or r["break_even_cost_bps"] > r["one_way_bps_assumed"]
    assert r["deflated_sharpe"] is not None
    assert r["trials"]["count"] == 1
    assert any("funding" in w for w in report.warnings)
    assert any("leverage" in w for w in report.warnings)
    (row,) = _rows(exp_dir)
    assert row["status"] == "ok" and row["symbol"] == SYMBOL


def test_market_without_signal_is_not_a_candidate(isolated_env):
    write_assets(isolated_env, [SYMBOL])
    write_market([SYMBOL], DATA_START, HOLDOUT, beta=0.0)
    _risk_profile(isolated_env)
    report = run_backtest(_experiment(isolated_env), draws=40, progress=quiet)
    assert not report.result["criteria"]["all_met"]


def test_identical_backtest_is_reused_and_trials_accumulate_across_experiments(planted):
    first = _experiment(planted, "first")
    assert run_backtest(first, draws=20, progress=quiet).result["trials"]["count"] == 1
    again = run_backtest(first, draws=20, progress=quiet)
    assert again.reused and again.result["trials"]["count"] == 1

    second = _experiment(planted, "second", threshold=0.3)
    report = run_backtest(second, draws=20, progress=quiet)
    assert not report.reused
    assert report.result["trials"]["count"] == 2
    assert len(_rows(first)) == 1 and len(_rows(second)) == 1

    third = run_backtest(first, draws=20, rerun=True, progress=quiet)
    assert third.result["trials"]["count"] == 2


def test_changing_thresholds_is_not_another_trial(planted):
    exp_dir = _experiment(planted)
    first = run_backtest(exp_dir, draws=20, progress=quiet)
    _edit_yaml(exp_dir / "setup.yaml", lambda s: s["evaluation"].update(criteria={"min_trades": 5}))
    again = run_backtest(exp_dir, draws=20, progress=quiet)
    assert again.reused and again.run_id == first.run_id
    assert again.result["trials"]["count"] == 1
    assert again.result["criteria"]["thresholds"]["min_trades"] == 5
    assert len(_rows(exp_dir)) == 1


def test_changing_the_baseline_draws_recomputes_without_a_new_trial(planted):
    exp_dir = _experiment(planted)
    run_backtest(exp_dir, draws=20, progress=quiet)
    again = run_backtest(exp_dir, draws=30, progress=quiet)
    assert not again.reused
    assert again.result["random_baseline"]["draws"] == 30
    assert again.result["trials"]["count"] == 1


def test_draws_must_be_positive(planted):
    with pytest.raises(TradingError, match="draws"):
        run_backtest(_experiment(planted), draws=0, progress=quiet)


SIDE_TEMPLATE = """
import polars as pl


def signals(bars):
    return bars.with_columns({expression}.alias("side")).select("side")
"""


@pytest.mark.parametrize("expression", ["pl.lit(0.7)", "pl.lit(float('nan'))", "pl.lit('long')"])
def test_side_must_be_whole_numbers(planted, expression):
    exp_dir = _experiment(planted, strategy=SIDE_TEMPLATE.format(expression=expression))
    with pytest.raises(TradingError, match="side"):
        run_backtest(exp_dir, draws=5, progress=quiet)


def test_null_side_means_flat(planted):
    expression = "pl.lit(None, dtype=pl.Float64)"
    report = run_backtest(_experiment(planted, strategy=SIDE_TEMPLATE.format(expression=expression)),
                          draws=5, progress=quiet)
    assert report.result["summary"]["n_trades"] == 0


def test_cost_sweep_at_the_assumed_cost_reproduces_the_backtest(planted):
    exp_dir = _experiment(planted, setup_edit=lambda s: s["costs"].update(sensitivity_bps=[0, 6, 12]))
    result = run_backtest(exp_dir, draws=5, progress=quiet).result
    assert result["one_way_bps_assumed"] == 6.0
    assert result["cost_sweep"][1]["net_return"] == pytest.approx(result["summary"]["net_return"])


def test_missing_contract_specification_asks_the_user(planted):
    _risk_profile(planted, spec=False)
    with pytest.raises(TradingError, match="Ask the user"):
        run_backtest(_experiment(planted), draws=5, progress=quiet)


def test_enabled_trade_overlay_is_refused_not_ignored(planted):
    _risk_profile(planted, edit=lambda d: d["trade_management"]["trailing_stop"].update(enabled=True))
    with pytest.raises(UnimplementedError, match="trailing_stop"):
        run_backtest(_experiment(planted), draws=5, progress=quiet)


def test_enabled_break_even_is_simulated(planted):
    _risk_profile(planted, edit=lambda d: d["trade_management"]["break_even"].update(
        enabled=True, trigger_atr=1.0, offset_atr=0.0))
    exp_dir = _experiment(planted)
    report = run_backtest(exp_dir, draws=10, progress=quiet)
    assert report.result["summary"]["n_trades"] > 0
    assert _rows(exp_dir)[0]["status"] == "ok"


def test_signal_that_reads_the_future_is_refused(planted):
    with pytest.raises(LookAheadError):
        run_backtest(_experiment(planted, strategy=LOOKAHEAD_STRATEGY), draws=5, progress=quiet)


def test_signal_outside_the_state_space_is_refused(planted):
    exp_dir = _experiment(planted, strategy=SHORTING_STRATEGY,
                          setup_edit=lambda s: s["mapping"].update(position_state_space="long_only"))
    with pytest.raises(TradingError, match="outside the allowed"):
        run_backtest(exp_dir, draws=5, progress=quiet)


def test_slippage_must_be_declared_in_bps(planted):
    exp_dir = _experiment(planted, setup_edit=lambda s: s["costs"].pop("slippage_bps"))
    with pytest.raises(TradingError, match="slippage_bps"):
        run_backtest(exp_dir, draws=5, progress=quiet)


def test_quoted_spread_needs_next_quote_execution(planted):
    exp_dir = _experiment(planted, setup_edit=lambda s: s["costs"].update(slippage_model="quoted_half_spread"))
    with pytest.raises((TradingError, UnimplementedError)):
        run_backtest(exp_dir, draws=5, progress=quiet)


def test_strategy_without_signals_function_is_refused(planted):
    with pytest.raises(TradingError, match="signals"):
        run_backtest(_experiment(planted, strategy="x = 1\n"), draws=5, progress=quiet)


def test_unknown_criteria_key_is_refused(planted):
    exp_dir = _experiment(planted, setup_edit=lambda s: s["evaluation"].update(criteria={"min_sharpe": 1}))
    with pytest.raises(TradingError, match="unknown keys"):
        run_backtest(exp_dir, draws=5, progress=quiet)


def test_cli_backtest_prints_the_report(planted, capsys):
    exp_dir = _experiment(planted)
    assert main(["backtest", str(exp_dir), "--draws", "20"]) == 0
    out = capsys.readouterr().out
    assert "the sealed holdout was not read" in out
    for line in ("net return, folds compounded", "break-even cost", "same signal at random timing", "Deflated Sharpe",
                 "verdict:"):
        assert line in out


def test_deflated_sharpe_falls_back_to_the_sampling_variance_and_penalizes_more_trials():
    from trading_engine.backtest.metrics import deflated_sharpe

    summary = {"sharpe_native": 0.05, "n_bars": 1000, "skewness": 0.0, "excess_kurtosis": 0.0}
    single = deflated_sharpe(summary, [0.05], 1, 8760)
    many = deflated_sharpe(summary, [0.05], 8, 8760)
    assert many["variance_source"] == "sampling_variance"
    assert many["probability"] < single["probability"]


STRUCTURAL_STRATEGY = '''
import polars as pl


def signals(bars):
    imbalance = ((pl.col("buy_volume") - pl.col("sell_volume")) / pl.col("volume")).fill_nan(0.0)
    side = pl.when(imbalance > 0.2).then(1).when(imbalance < -0.2).then(-1).otherwise(0)
    swing_low = pl.min_horizontal(pl.col("low").rolling_min(5), pl.col("close") * 0.999)
    swing_high = pl.max_horizontal(pl.col("high").rolling_max(5), pl.col("close") * 1.001)
    level = pl.when(side > 0).then(swing_low).when(side < 0).then(swing_high)
    return bars.select(side.alias("side"), {level}.alias("invalidation"))
'''


def _structural_strategy(level: str = "level") -> str:
    return STRUCTURAL_STRATEGY.format(level=level)


def _structural_profile(data: dict) -> None:
    tm = data["trade_management"]
    tm["stop_loss"] = {"method": "structural", "buffer_atr": 0.25}
    tm["take_profit"] = {"reward_risk": 2.0}
    tm["break_even"] = {"enabled": True, "trigger_r": 1.0, "offset_atr": 0.0}


def test_structural_stops_are_simulated_and_logged(planted):
    _risk_profile(planted, edit=_structural_profile)
    exp_dir = _experiment(planted, strategy=_structural_strategy())
    report = run_backtest(exp_dir, draws=10, progress=quiet)
    assert report.result["summary"]["n_trades"] > 0
    assert report.result["random_baseline"] is not None
    assert _rows(exp_dir)[0]["status"] == "ok"


def test_structural_stops_need_the_invalidation_column(planted):
    _risk_profile(planted, edit=_structural_profile)
    with pytest.raises(TradingError, match="'invalidation' column"):
        run_backtest(_experiment(planted), draws=5, progress=quiet)


def test_invalidation_on_the_wrong_side_of_the_close_is_refused(planted):
    _risk_profile(planted, edit=_structural_profile)
    exp_dir = _experiment(planted, strategy=_structural_strategy(level='(pl.col("close") * 1.01)'))
    with pytest.raises(TradingError, match="below the close for a long"):
        run_backtest(exp_dir, draws=5, progress=quiet)


FUTURE_LEVEL_STRATEGY = '''
import polars as pl


def signals(bars):
    level = pl.min_horizontal(pl.col("low").shift(-1) * 0.99, pl.col("close") * 0.999)
    return bars.select(pl.lit(1).alias("side"), level.alias("invalidation"))
'''


def test_invalidation_that_reads_the_future_is_refused(planted):
    _risk_profile(planted, edit=_structural_profile)
    exp_dir = _experiment(planted, strategy=FUTURE_LEVEL_STRATEGY)
    with pytest.raises(LookAheadError):
        run_backtest(exp_dir, draws=5, progress=quiet)


def test_invalidation_column_is_ignored_with_atr_stops_and_says_so(planted):
    report = run_backtest(_experiment(planted, strategy=_structural_strategy()), draws=5, progress=quiet)
    assert any("'invalidation' column" in w and "ignored" in w for w in report.warnings)


HELD_LEVEL_STRATEGY = '''
import polars as pl


def signals(bars):
    first = pl.int_range(pl.len()) == 0
    level = pl.when(first).then(pl.col("close") * 0.99).otherwise(pl.col("close") * 1.01)
    return bars.select(pl.lit(1).alias("side"), level.alias("invalidation"))
'''


def test_invalidation_is_checked_where_the_side_starts_not_where_it_is_held(planted):
    _risk_profile(planted, edit=_structural_profile)
    # The side starts on the first bar, before the validation windows; each window starts flat, so its first
    # entry reads a held row whose level the price has crossed: it is skipped and counted, not refused.
    summary = run_backtest(_experiment(planted, strategy=HELD_LEVEL_STRATEGY), draws=5, progress=quiet).result["summary"]
    assert summary["n_trades"] == 0 and summary["skipped_invalid_stop"] > 0
