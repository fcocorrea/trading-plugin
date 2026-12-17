# ema_cross_trend_volume_15m

Pre-registration drafted by the agent on 2026-12-17 during the `/trading:discover USTEC` run (strategy 65).

## Hypothesis
On the cash bars of the US sessions of USTECc (Nasdaq 100 CFD), when the 9-bar EMA of the 15m cash closes crosses the
21-bar EMA in the direction of the 80-bar EMA's slope (about three sessions) and the cross bar's tick volume is above
the mean of the previous 20 cash bars, price continues in the cross direction: entering at the next open with the stop
beyond the extreme of the last 5 cash bars and the target at 2R gives a positive net return after costs on the 60
validation windows.

## Economic mechanism
Moving-average crossovers are the most widely followed trend signal (Murphy, ch. 9); with a trend filter they enter the
resumption of the larger move after a counter-trend swing, and a cross on rising participation means the swing is over
and the trend's buyers are back. Trend-following and momentum flows react to the same signals, so the move after a
confirmed cross carries their orders (strategy_map: edge_source flow_predictability). The other side: the counter-trend
traders of the swing that just ended. The structural invalidation is the extreme of the swing the cross came from (the
lowest low of the last 5 bars for a long): below it the swing was not over.

## Pre-registration
Confirmatory: the rules and parameters of `strategy.md` as written (EMAs 9, 21 and 80 on cash closes across sessions,
80-bar EMA change over 4 bars in the cross direction, cross bar tick volume above the mean of the previous 20 cash bars,
decisions 10:00 to 14:45 New York, one entry a day, stop 0.25 ATR beyond the extreme of the last 5 cash bars of the session, target 2R,
break-even at 1R, flat at 15:45), one ridge baseline, one backtest: 2 trials. The spans are the conventional ones, set
before any return was looked at; only entry counts were checked. Other spans and other filters are not part of this setup.

## Success criteria
Signal: mean rank IC of the ridge baseline (features on the cash rows) against the 1h forward return, HAC interval
excluding zero. Strategy: the plugin defaults on the validation windows (net return > 0, >= 100 trades, >= 60% positive
folds, break-even >= 2x the assumed cost, DSR >= 0.95, drawdown below the first stop_new level, beats 95% of random timing).

## Kill criteria
Fewer than 100 trades; break-even cost below the assumed 0.5 bps; non-positive gross return at 0 bps.

## Reference code (ML4T)
Commit 74a9c4668b7b932655d771b5dc13c37a020dd15b of https://github.com/stefan-jansen/machine-learning-for-trading
(B = `https://github.com/stefan-jansen/machine-learning-for-trading/blob/74a9c4668b7b932655d771b5dc13c37a020dd15b/`).
- Price and volume features (moving averages, relative volume): B `08_financial_features/01_price_volume_features.py#L967-L984`;
  the session-bounded windows follow B `case_studies/nasdaq100_microstructure/03_financial_features.py#L645-L662`. The
  repository has no crossover rule; the EMAs are polars `ewm_mean(span, adjust=False)`.
- Swing extreme as a trailing min/max: B `14_latent_factors/08_supervised_autoencoder.py#L207-L212` (trailing extremes,
  here of high and low over 5 cash bars).
- Exits: B `19_risk_management/02_exit_strategies.py#L224-L245`, `#L584-L635` (stop and target replaced by the structural
  stop and 2R); break-even B `19_risk_management/03_position_sizing_mae_mfe.py#L436-L512`; sizing B
  `19_risk_management/03_position_sizing_mae_mfe.py#L158-L209`.
- Walk-forward: B `utils/cv_splits.py#L272-L444`. Deflated Sharpe: B `16_strategy_simulation/12_dsr_validation.py#L107-L183`.

## Preflight checks (ch06)
- [x] Timing: truncation tests in `test_strategy.py` (10 passing).
- [x] Coverage: USTECc `bars_1m` 2019-07-16 to 2026-12-15.
- [x] Trading intensity (frequency only): 235 entries before the holdout, about 175 in the validation windows.

## Decision log
| date | setup_version | change | type (parameter / mechanic) | reason |
|------|---------------|--------|-----------------------------|--------|
| 2026-12-17 | v1 | initial setup | mechanic | strategy 65 of the discover run |
| 2026-12-17 | v1 | swing extreme bounded by the session, before any run | mechanic | across the night the 5-bar window reached the previous session's extremes, past the gap (median stop 4.1 ATR, p95 8.9); frequency only |

## Results
2026-12-17: ridge IC -0.001 (HAC t -0.06); backtest 1716c02511ff net +2.91%, 175 trades, 26/60 positive windows, break-even 3.66 bps (7.3x), beats 99% of random timing, DSR 0.510. Inconclusive (see strategy.md).
