# failed_breakout_spring_upthrust_1h

Pre-registration drafted by the agent inside `/trading:discover`; the user did not write these sections.

## Hypothesis
A bar that pierces the 48-hour low (high) and closes back inside, in the rejecting half of the bar and with volume at least 1.5x the previous 24-bar mean, is followed by a reversal over 12 hours: net return after costs is positive on the 30 validation windows.

## Economic mechanism
Stops rest beyond obvious extremes; a break that closes back inside on heavy volume shows the stops were absorbed by passive liquidity and nobody followed (strategy_map: price_based, edge_source liquidity_provision).

## Pre-registration
Confirmatory: rules and parameters of `strategy.md` as written, one ridge baseline, one backtest. The extreme window and volume ratio were chosen among six combinations from entry counts only (frequency, no returns), disclosed in `strategy.md`.

## Success criteria
Signal: mean rank IC across folds with a HAC interval excluding zero. Strategy: the plugin defaults on the validation windows (net return > 0, >= 100 trades, >= 60% positive folds, break-even >= 2x the assumed cost, DSR >= 0.95, drawdown below the first stop_new level, beats 95% of random timing).

## Kill criteria
Fewer than 100 trades; break-even cost below the assumed 1 bps; non-positive gross return at 0 bps; baseline IC indistinguishable from zero in most of the 30 folds.

## Reference code (ML4T)
Book commit 74a9c4668b7b932655d771b5dc13c37a020dd15b (via ml4t-code-scout, see the first experiments of this workspace): labels `case_studies/crypto_perps_funding/02_labels.py#L255-L277`; walk-forward `utils/cv_splits.py#L272-L444`; relative volume `08_financial_features/01_price_volume_features.py#L975-L980`; ATR 2x/3x stop-first `19_risk_management/02_exit_strategies.py#L224-L245`, `#L584-L630`; sizing `19_risk_management/03_position_sizing_mae_mfe.py#L158-L209`; DSR `16_strategy_simulation/12_dsr_validation.py#L107-L180`.

## Preflight checks (ch06)
- [x] Timing: features at t use only data available at t; execution at the next open.
- [x] Coverage: 1167 days stored without warnings.
- [x] Trading intensity: 563 events (294 springs, 269 upthrusts) counted on the 900 validation days (frequency only).

## Decision log
| date | setup_version | change | type (parameter / mechanic) | reason |
|------|---------------|--------|-----------------------------|--------|
| 2026-12-15 | v1 | initial setup | mechanic | third strategy of the session-structure discover run |

## Results
Results and conclusions: see `Conclusions` in `strategy.md`, the run records in `run_log/registry.db`, and the comparison of all experiments in `../../strategy-results.md`. The sealed holdout was not read.
