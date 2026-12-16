# intraday_momentum_us_session_1h

Pre-registration drafted by the agent inside `/trading:discover`; the user did not write these sections.

## Hypothesis
At the 14:00 UTC close, when the forming UTC day has moved at least 0.5 daily ATR, closes in the extreme 30% of its
running range in the direction of the move, and its volume so far is at least the pro-rated 20-day mean, ETH keeps
moving in that direction until 24:00 UTC: net return after costs is positive on the 30 validation windows.

## Economic mechanism
Intraday time-series momentum: flows concentrated in the US session (institutional desks, spot ETF creations and
redemptions, hedging) act with a delay on information traded earlier in the day (strategy_map: price_based,
edge_source flow_predictability). Literature: Gao, Han, Li and Zhou (2018), "Market intraday momentum", Journal of
Financial Economics; intraday momentum documented on hourly crypto returns in later studies.

## Pre-registration
Confirmatory: rules and parameters of `strategy.md` as written, one ridge baseline, one backtest. Third strategy of the
ETHUSDT run (budget declared before starting: at most 4 strategies on ETHUSDT).

## Success criteria
Signal: mean rank IC across folds with a HAC interval excluding zero. Strategy: the plugin defaults on the validation
windows (net return > 0, >= 100 trades, >= 60% positive folds, break-even >= 2x the assumed cost, DSR >= 0.95, drawdown
below the first stop_new level, beats 95% of random timing).

## Kill criteria
Fewer than 100 trades; break-even cost below the assumed 1 bps; non-positive gross return at 0 bps.

## Reference code (ML4T)
Book commit 74a9c4668b7b932655d771b5dc13c37a020dd15b (via `ml4t-code-scout` in earlier experiments of this workspace):
labels `case_studies/crypto_perps_funding/02_labels.py#L255-L277`; walk-forward `utils/cv_splits.py#L272-L444`; relative
volume `08_financial_features/01_price_volume_features.py#L975-L980`; ATR 2x/3x stop-first
`19_risk_management/02_exit_strategies.py#L224-L245`, `#L584-L630`; sizing
`19_risk_management/03_position_sizing_mae_mfe.py#L158-L209`; DSR `16_strategy_simulation/12_dsr_validation.py#L107-L180`.
Higher-timeframe views through the engine's `trading_engine.mtf` (forming and closed daily bars), as the
`strategy-discovery` skill requires; no resampling of its own.

## Preflight checks (ch06)
- [ ] Timing: features at t use only data available at t; execution at the next open.
- [ ] Coverage: ETHUSDT `bars_1m` 2023-10-01 to 2026-12-10.
- [ ] Trading intensity: entry counts on the 900 validation days (frequency only).

## Decision log
| date | setup_version | change | type (parameter / mechanic) | reason |
|------|---------------|--------|-----------------------------|--------|
| 2026-12-16 | v1 | initial setup | mechanic | third strategy of the ETHUSDT discover run |

## Results
See `Conclusions` in `strategy.md`, `run_log/registry.db` and `../../strategy-results.md`. The sealed holdout was not read.
