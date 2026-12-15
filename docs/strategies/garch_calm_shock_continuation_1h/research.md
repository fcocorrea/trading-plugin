# garch_calm_shock_continuation_1h

Pre-registration drafted by the agent inside `/trading:discover`; the user did not write these sections.

## Hypothesis
An hourly return of at least 3 GARCH-standardized units in either direction, from a regime whose volatility forecast is at or below its weekly median and with volume at least 1.5x the previous 24-bar mean, continues in the same direction over 12 hours: net return after costs is positive on the 30 validation windows.

## Economic mechanism
A move far larger than the regime-conditional expectation is new information that is incorporated gradually, and it forces stops and volatility-targeting strategies to follow (strategy_map: price_based, edge_source informational_advantage).

## Pre-registration
Confirmatory: rules and parameters of `strategy.md` as written, one ridge baseline, one backtest. The shock size, calm filter and volume ratio were chosen among eight combinations from entry counts only. The GARCH parameters are fixed in `features.py` from data before the first validation window; the Gaussian likelihood and the 1h returns in bps are declared there. Seed: none (deterministic Nelder-Mead from three fixed starting points). (frequency, no returns), disclosed in `strategy.md`.

## Success criteria
Signal: mean rank IC across folds with a HAC interval excluding zero. Strategy: the plugin defaults on the validation windows (net return > 0, >= 100 trades, >= 60% positive folds, break-even >= 2x the assumed cost, DSR >= 0.95, drawdown below the first stop_new level, beats 95% of random timing).

## Kill criteria
Fewer than 100 trades; break-even cost below the assumed 1 bps; non-positive gross return at 0 bps; baseline IC indistinguishable from zero in most of the 30 folds.

## Reference code (ML4T)
GARCH and the other four quant methods: `skills/strategy-discovery/references/quant-methods.md` of the plugin. Book commit 74a9c4668b7b932655d771b5dc13c37a020dd15b (via ml4t-code-scout, see the first experiments of this workspace): labels `case_studies/crypto_perps_funding/02_labels.py#L255-L277`; walk-forward `utils/cv_splits.py#L272-L444`; relative volume `08_financial_features/01_price_volume_features.py#L975-L980`; ATR 2x/3x stop-first `19_risk_management/02_exit_strategies.py#L224-L245`, `#L584-L630`; sizing `19_risk_management/03_position_sizing_mae_mfe.py#L158-L209`; DSR `16_strategy_simulation/12_dsr_validation.py#L107-L180`.

## Preflight checks (ch06)
- [x] Timing: features at t use only data available at t; execution at the next open.
- [x] Coverage: 1167 days stored without warnings.
- [x] Trading intensity: 161 events counted on the 900 validation days (frequency only).

## Decision log
| date | setup_version | change | type (parameter / mechanic) | reason |
|------|---------------|--------|-----------------------------|--------|
| 2026-12-15 | v1 | initial setup | mechanic | fifth strategy of the session-structure discover run |

## Results
Results and conclusions: see `Conclusions` in `strategy.md`, the run records in `run_log/registry.db`, and the comparison of all experiments in `../../strategy-results.md`. The sealed holdout was not read.
