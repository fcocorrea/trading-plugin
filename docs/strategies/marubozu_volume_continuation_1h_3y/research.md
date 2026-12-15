# marubozu_volume_continuation_1h_3y

Pre-registration drafted by the agent inside `/trading:discover`; the user did not write these sections.

## Hypothesis
A 1h bar with range at least 1.5 ATR, close in the extreme 15% of its range and volume at least 1.5x the previous 24-bar mean is followed by continuation over 12 hours: net return after costs is positive on the 30 validation windows.

## Economic mechanism
A bar that closes at its extreme on heavy volume shows one side in control; stops and late participants chase it on the following bars (strategy_map: price_based, edge_source risk_compensation).

## Pre-registration
Confirmatory: rules and parameters of `strategy.md` as written, one ridge baseline, one backtest. Window and threshold choices made from entry counts (frequency only, no returns) are disclosed in `strategy.md`.

## Success criteria
Signal: mean rank IC across folds with a HAC interval excluding zero. Strategy: the plugin defaults on the validation windows (net return > 0, >= 100 trades, >= 60% positive folds, break-even >= 2x the assumed cost, DSR >= 0.95, drawdown below the first stop_new level, beats 95% of random timing).

## Kill criteria
Fewer than 60 trades; break-even cost below the assumed 1 bps; non-positive gross return at 0 bps; baseline IC indistinguishable from zero in most of the 30 folds.

## Reference code (ML4T)
Book commit 74a9c4668b7b932655d771b5dc13c37a020dd15b (via ml4t-code-scout, see the first experiments of this workspace): labels `case_studies/crypto_perps_funding/02_labels.py#L255-L277`; walk-forward `utils/cv_splits.py#L272-L444`; deltas and acceleration `case_studies/crypto_perps_funding/03_financial_features.py#L522-L547`; flow over windows `case_studies/nasdaq100_microstructure/03_financial_features.py#L522-L538`, `#L698-L714`; relative volume `08_financial_features/01_price_volume_features.py#L975-L980`; ATR 2x/3x stop-first `19_risk_management/02_exit_strategies.py#L224-L245`, `#L584-L630`; sizing `19_risk_management/03_position_sizing_mae_mfe.py#L158-L209`; DSR `16_strategy_simulation/12_dsr_validation.py#L107-L180`.

## Preflight checks (ch06)
- [x] Timing: features at t use only data available at t; execution at the next open.
- [x] Coverage: 1167 days stored without warnings.
- [x] Trading intensity: 179 entries counted on the original 300 validation days (frequency only).

## Decision log
| date | setup_version | change | type (parameter / mechanic) | reason |
|------|---------------|--------|-----------------------------|--------|
| 2026-12-14 | v1 | initial setup | mechanic | third strategy of the higher-cadence discover run |
| 2026-12-14 | v1 | longer history (2023-10-01), 30 folds, same rules | parameter | re-test of `marubozu_volume_continuation_1h` with about three years of data; criteria unchanged at the plugin defaults |

## Results
Results and conclusions: see `Conclusions` in `strategy.md`, the run records in `run_log/registry.db`, and the comparison of all experiments in `../../strategy-results.md` (also published in the plugin repository as `docs/strategy-results.md`). The sealed holdout was not read.
