# bos_fvg_retrace_15m

Pre-registration drafted by the agent on 2026-12-17 during the `/trading:discover USTECc` Smart Money Concepts run
(strategy 68).

## Hypothesis
On the regular US sessions of USTECc (Nasdaq 100 CFD), the rule of `strategy.md` (break of the last confirmed 15m swing high (low) on the cash series + three-bar fair value gap left by a displacement bar with tick volume above its 20-bar mean + first retrace into the gap that closes without filling it; break direction; structural stop beyond the bar that launched the displacement, target 2R; flat at 15:45 New York) gives a positive net
return after costs on the 60 validation windows, entering at the next open with the structural stop and a 2R target.

## Economic mechanism
A displacement that breaks structure on heavy participation reflects an imbalance between aggressive buyers and resting sellers; latecomers who missed the move and the initiators adding to it buy the first pullback into the zone where the imbalance happened, so the retrace tends to hold (strategy_map: edge_source flow_predictability). The other side: counter-trend sellers fading the breakout.

## Pre-registration
Confirmatory: the rules and parameters of `strategy.md` as written (5-bar fractal swings, gap of three consecutive cash bars, displacement volume above the mean of 20 cash bars, retrace within 12 bars, decisions 10:00 to 14:45, one entry a day, flat 15:45, ATR 14, buffer 0.25 ATR, target 2R, break-even at 1R); one ridge baseline on the declared
feature families against the 1h forward return, one backtest: 2 trials for this strategy. The definitions follow the
usual Smart Money Concepts conventions (5-bar fractal swings, three-bar fair value gaps, session reference levels) and
were fixed before any return was looked at; only entry counts and stop distances were checked. Alternative definitions
are not part of this setup. The DSR also counts every backtest logged on USTECc over the same windows (8 from the run of
strategies 59-66 plus the ones of this run).

## Success criteria
Signal: mean rank IC of the ridge baseline (features on the cash rows) against the 1h forward return, HAC interval
excluding zero. Strategy: the plugin defaults on the validation windows (net return > 0, >= 100 trades, >= 60% positive
folds, break-even >= 2x the assumed cost, DSR >= 0.95, drawdown below the first stop_new level, beats 95% of random timing).

## Kill criteria
Fewer than 100 trades; break-even cost below the assumed 0.5 bps; non-positive gross return at 0 bps.

## Reference code (ML4T)
Commit 74a9c4668b7b932655d771b5dc13c37a020dd15b of https://github.com/stefan-jansen/machine-learning-for-trading
(B = `https://github.com/stefan-jansen/machine-learning-for-trading/blob/74a9c4668b7b932655d771b5dc13c37a020dd15b/`). The repository has no code for fair value gaps, order blocks, liquidity sweeps, break of structure or
change of character, swing pivots or fractals, or prior-day and overnight levels (searched by `ml4t-code-scout`); those
definitions are the agent's own, written causally (pivots confirmed after their right side closes).
- Trailing range extremes and range position, the nearest the book gets to structure: B
  `case_studies/us_equities_panel/03_financial_features.py#L473-L486`, B `case_studies/fx_pairs/03_financial_features.py#L362-L379`,
  B `14_latent_factors/08_supervised_autoencoder.py#L207-L212`.
- Session clock and session-bounded windows: B `case_studies/nasdaq100_microstructure/03_financial_features.py#L645-L662`,
  B `case_studies/nasdaq100_microstructure/02_labels.py#L186-L230`; open versus previous close gap: B
  `08_financial_features/01_price_volume_features.py#L252-L262`.
- Relative volume: B `08_financial_features/01_price_volume_features.py#L975-L984`, B
  `case_studies/utils/feature_engineering.py#L243-L288` (tick volume: only the ratio form carries over).
- Barriers: B `07_defining_the_learning_task/03_label_methods.py#L829-L864` (per-row barrier columns; here the stop is
  structural and the target 2R), B `19_risk_management/02_exit_strategies.py#L224-L245` (stop first, gap-through fills);
  break-even B `19_risk_management/03_position_sizing_mae_mfe.py#L436-L512`; sizing B
  `19_risk_management/03_position_sizing_mae_mfe.py#L158-L209`.
- Walk-forward: B `utils/cv_splits.py#L272-L444`. Deflated Sharpe: B `16_strategy_simulation/12_dsr_validation.py#L107-L183`.

## Preflight checks (ch06)
- [x] Timing: truncation tests in `test_strategy.py`.
- [x] Coverage: USTECc `bars_1m` 2019-07-16 to 2026-12-15 (`check-data`, 2026-12-17).
- [x] Trading intensity (frequency only): Entry counts before the holdout (frequency only): 393 (150 long, 243 short), 109 before the first validation window, so about 284 fall in the validation windows.

## Decision log
| date | setup_version | change | type (parameter / mechanic) | reason |
|------|---------------|--------|-----------------------------|--------|
| 2026-12-17 | v1 | initial setup | mechanic | strategy 68 of the SMC discover run |
| 2026-12-17 | v1 | the invalidation level is recorded on the trigger row (it was written only while a setup stayed active, and a new setup on the same bar could overwrite it) | mechanic | bug found by the entry count (stop distance NaN), fixed before any run; frequency only |

## Results
2026-12-17: ridge baseline failed to train; backtest 26ebac6b531b net +3.36%, 284 trades, 32/60 positive windows, break-even 2.78 bps (5.6x), beats 99% of random timing, DSR 0.431 (10 trials). Inconclusive (see strategy.md).
