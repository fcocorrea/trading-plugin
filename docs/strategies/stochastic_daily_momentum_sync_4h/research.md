# stochastic_daily_momentum_sync_4h

New strategy of the 2026-12-15 discovery run. Single symbol (LINKUSDT), 4-hour decision bars with a
closed daily view (`trading_engine.mtf`), rule-based strategy in a versioned setup (ML4T ch06-ch08).
The prior 16 LINKUSDT experiments (8 on 1h, 8 on 4h; reports of 2026-12-13 and 2026-12-14) were read
first; none was profitable, and this rule differs in indicators, entry logic and exit logic from all
of them. Choice of frame: 4h swing keeps the estimated round trip (~12 bps) small relative to the
2 ATR / 4 ATR barriers, and the 1d view is new context unavailable in the single-timeframe prior
experiments.

## Hypothesis
When the closed daily slow stochastic %K is above %D, the 4h slow stochastic %K is above %D and above 50, and the 4h 3-bar volume ratio is at least 0.8, the next 24 hours tend to continue up; the mirror holds down.

## Economic mechanism
The slow stochastic locates the close inside its recent range and smooths it; %K above %D and above 50 says momentum is still improving in the upper half of the range on both scales. Traders anchoring on overbought/oversold levels fade it too early, while the smoothed %K/%D progression shows the move is still being built; volume participation confirms it is not a thin drift (edge_source: flow_predictability).

## Pre-registration
Fixed before any validation window was run (2026-12-15):
- Confirmatory: the strategy's net return after costs on the 6 validation windows is positive, has at
  least 100 trades, is positive in at least 60% of folds, survives twice the assumed cost, has a
  Deflated Sharpe >= 0.95 with accumulated trials, maximum drawdown below the 15% ladder level, and
  beats 95% of the random-timing draws with the same exits.
- Parameters, not grid-searched on validation: indicators and thresholds are those written in
  `strategy.md`; ATR(14) on 4h, stop 2.0 ATR, take-profit 4.0 ATR, break-even at 2.0 ATR covering
  costs, risk 1% of equity, concentration cap 25%, fees maker 2 / taker 5 bps, slippage 1.0 bps per
  fill; funding is not modeled and results exclude it.
- Secondary diagnostic hypotheses: `daily_stochastic__k_minus_d_1d`, `intraday_stochastic__k_minus_d_4h` and `intraday_stochastic__k_4h` have a positive rank IC on the 24h forward return.
- No threshold changes after a validation result. Model menu: one `ridge` config, diagnostic only.
- Pre-validation frequency preflight: state active 16.8% of pre-validation bars with 62 state entries in 750 bars (no returns read); parameters fixed without changes.

## Success criteria
All of the backtest's checks on the validation windows: net return after fees and slippage positive;
at least 100 trades; at least 60% of folds positive; break-even cost at least 2x the assumed 6 bps;
Deflated Sharpe >= 0.95 with accumulated trials; maximum drawdown below the 15% ladder level;
beating at least 95% of 200 random-timing draws.

## Kill criteria
- Net return negative with at least 100 trades: the mechanism does not pay after costs; close the
  setup version rather than tuning thresholds.
- Break-even cost below the assumed 6 bps with a positive gross return: the edge exists but is
  smaller than the spread.
- Fewer than 100 trades: report inconclusive; do not loosen the rules to manufacture trades.
- Maximum drawdown at or above the 15% ladder level with at least 100 trades: closed on risk.

## Reference code (ML4T)
Local copy `ml4t-ref status`: commit `2ec9b73ca06df41e73d7764401c4d6374f2b33b7` (2026-12-01).
Verified scout references (common protocol):
- Walk-forward folds stepped back from the holdout, purge = label horizon:
  `utils/cv_splits.py` L125-L161 (`_purge_holdout_touching_validation`), L376-L444 (`generate_cv_splits`)
  and `utils/modeling.py` L586-L605.
  https://github.com/stefan-jansen/machine-learning-for-trading/blob/2ec9b73ca06df41e73d7764401c4d6374f2b33b7/utils/cv_splits.py#L125-L161
  https://github.com/stefan-jansen/machine-learning-for-trading/blob/2ec9b73ca06df41e73d7764401c4d6374f2b33b7/utils/cv_splits.py#L376-L444
- Next-open forward return labels: `07_defining_the_learning_task/03_label_methods.py` L208-L220;
  ATR barrier scaling L829-L864.
  https://github.com/stefan-jansen/machine-learning-for-trading/blob/2ec9b73ca06df41e73d7764401c4d6374f2b33b7/07_defining_the_learning_task/03_label_methods.py#L208-L220
- ATR stop/take-profit and gap-aware stop-first barrier fill: `19_risk_management/02_exit_strategies.py`
  L224-L245 (`long_barrier_fill`), L584-L635 (`ATRStopConfig`, `simulate_atr_exits`).
  https://github.com/stefan-jansen/machine-learning-for-trading/blob/2ec9b73ca06df41e73d7764401c4d6374f2b33b7/19_risk_management/02_exit_strategies.py#L224-L245
  https://github.com/stefan-jansen/machine-learning-for-trading/blob/2ec9b73ca06df41e73d7764401c4d6374f2b33b7/19_risk_management/02_exit_strategies.py#L584-L635
- Fixed-fractional sizing with concentration cap: `19_risk_management/03_position_sizing_mae_mfe.py`
  L158-L209. https://github.com/stefan-jansen/machine-learning-for-trading/blob/2ec9b73ca06df41e73d7764401c4d6374f2b33b7/19_risk_management/03_position_sizing_mae_mfe.py#L158-L209
  Deviation: lot-step floor rounding down, minimum lot skips the trade.
- Deflated Sharpe / multiple testing: `07_defining_the_learning_task/07_multiple_testing.py`
  L1323-L1371; self-contained DSR in `16_strategy_simulation/12_dsr_validation.py` L107-L183.
  https://github.com/stefan-jansen/machine-learning-for-trading/blob/2ec9b73ca06df41e73d7764401c4d6374f2b33b7/07_defining_the_learning_task/07_multiple_testing.py#L1323-L1371
  https://github.com/stefan-jansen/machine-learning-for-trading/blob/2ec9b73ca06df41e73d7764401c4d6374f2b33b7/16_strategy_simulation/12_dsr_validation.py#L107-L183
- Relative volume, rolling slopes and momentum/volatility primitives:
  `08_financial_features/01_price_volume_features.py` L419-L434 (rolling regression slope),
  L968-L984 (relative volume), L1078-L1112 (VWAP distance);
  `case_studies/utils/feature_engineering.py` L176-L218, L243-L288.
  https://github.com/stefan-jansen/machine-learning-for-trading/blob/2ec9b73ca06df41e73d7764401c4d6374f2b33b7/08_financial_features/01_price_volume_features.py#L419-L434
  https://github.com/stefan-jansen/machine-learning-for-trading/blob/2ec9b73ca06df41e73d7764401c4d6374f2b33b7/08_financial_features/01_price_volume_features.py#L968-L984
- Multi-timeframe helpers `forming_bars`, `closed_bars`, `on_closed` are plugin code
  (`engine/trading_engine/mtf.py`, commit `cc2d32d`), not book code.
- Slow stochastic: the book repository only calls `ml4t.engineer.features.momentum` in `case_studies/us_equities_panel/03_financial_features.py` L424-L446 and `25_live_trading/_etfs_features.py` L125-L134; no in-repo formula exists. The standard 14-period slow stochastic 3/3 formula is implemented from scratch here (Murphy 10.5).
- Relative volume: `08_financial_features/01_price_volume_features.py` L968-L984.

## Preflight checks (ch06)
- [x] Timing: daily features are computed by `trading_engine.mtf.on_closed` on closed 1d bars; 4h features use rolling windows and positive shifts only. The runner recomputes features and the signal on truncated histories.
- [x] Coverage: `trading-engine check-data LINKUSDT` reports 423 validated days 2025-07-05 .. 2026-08-31, 67,403,798 trades, no missing day; this experiment reads [2025-10-01, 2026-09-01), validation 2026-02-03 .. 2026-08-31 (6 folds x 35D = 210 days, 1260 4h bars). Holdout [2026-09-01, 2026-12-13) was never fetched or read.
- [x] Trading intensity: state active 16.8% of pre-validation bars with 62 state entries in 750 bars (no returns read); parameters fixed without changes.. Trading intensity was checked only on the pre-validation warm-up [2025-10-01, 2026-02-03) without reading returns; expected re-entry after stops/take-profit while the state remains on adds trades. If validation ends below 100 trades, the result is reported as inconclusive, not tuned.

## Decision log
| date | setup_version | change | type (parameter / mechanic) | reason |
|------|---------------|--------|-----------------------------|--------|
| 2026-12-15 | v1 | initial setup: 4h decision cadence with a closed 1d view, rule written in `strategy.md` | mechanic | new strategy of the 2026-12-15 run |
| 2026-12-15 | v1 | parameters fixed before validation; one ridge baseline | parameter | pre-registered, no validation result read |

## Results
Model layer (run `ec3da6a313a1`, executed before the backtest): mean rank IC **0.1422**, HAC t 2.94, p 0.006, IC > 0 in 71% of the 31 weekly periods (time-series, 7D period). The pre-registered per-feature secondary hypotheses were not computed: `trading-engine run` reports only the pooled ridge IC (recorded as a reporting gap).

Strategy layer (backtest `f9b8b5d073ca`, 6 validation windows of `fwd_ret_24h`, 2026-02-03 .. 2026-08-31, 210 days, 1260 bars): 110 trades, net +2.03% compounded (folds +2.07%, +0.08%, -1.69%, -0.49%, +1.14%, +0.96%), gross +5.0272, fees 2.4763, slippage 0.4898, break-even 10.13 bps (1.7x the assumed 6 bps; needs 12 bps for 2x), beats 85% of 200 draws (median -2.44%, 5-95% -9.86% .. +5.90%), hold baseline +0.80%, max drawdown 2.12%, Sharpe annualized +0.56, Deflated Sharpe 0.026 with 28 trials. Verdict: **inconclusive**. Documented in `strategy.md`; volume is real, the 1.0 bps half spread is an estimate and funding is excluded.
