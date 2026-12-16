# gold_bollinger_rebound_reversion_4h

New strategy of the 2026-12-16 gold (XAUUSDc) discovery run. Single symbol (XAUUSDc, OTC CFD on the
`otc_cfd` market, Dukascopy 1-minute bid candles via `generic_bars_csv`), 4-hour decision bars,
long-only event rule in a versioned setup (ML4T ch06-ch08). All 24 prior LINKUSDT experiments, the
BTC strategies in `strategy-results.md`, and the six prior gold attempts were read first. This rule
is event-driven rather than a latched trend state: a close near the lower part of the Bollinger
channel that turns up on an orderly-volume bar is bought for a fixed 6-traded-bar hold. The Bollinger
squeeze strategy in this workspace traded a bandwidth-compression breakout outside the upper/lower
band on expanding volume and held a state; the cross-asset Bollinger strategy of this gold run used
%B > 0.7 with EURUSD confirmation and a latch exit; neither uses a lower-channel rebound with a
fixed time exit.

## Hypothesis
When a traded 4h gold close sits near the lower part of its 20-bar 2-sigma Bollinger channel
(%B between 0.1 and 0.35) and %B has risen over the last bar, while the last 3 bars' activity volume
is at most 1.2 times the 24-bar mean, the dip is an orderly short-term overreaction that snaps back
toward the channel middle over the next 6 traded bars (about one trading day), giving a positive net
return after costs.

## Economic mechanism
Gold's macro trend and daily flow can push price to the lower edge of its recent volatility
envelope when short-term sellers hit resting bids; when the move happens on ordinary or lower
activity volume (not a violent liquidation climax) and the close starts turning back up inside the
channel, the pressure is being absorbed by liquidity providers rather than driven by new
information. The fixed one-day hold captures the snap back toward the volume-weighted consensus as
impatient sellers finish and resting bids refill; who is on the other side: short-term sellers
reacting to the latest bars and stop-loss sellers near the lower band (edge_source:
liquidity_provision). Long-only because gold has secular positive demand and positive carry
asymmetry; the short mirror of a lower-channel dip is not symmetric in a market with positive
long-run drift.

## Pre-registration
Fixed before the validation run (2026-12-16):
- Confirmatory: the strategy's net return after costs on the 30 validation windows is positive, has
  at least 100 trades, is positive in at least 60% of folds, survives twice the assumed cost, has a
  Deflated Sharpe >= 0.95 with accumulated trials, maximum drawdown below the 15% ladder level, and
  beats 95% of the random-timing draws with the same exits.
- Parameters, not grid-searched on validation: indicators and thresholds are those written in
  `strategy.md` (Bollinger 20-bar, 2-sigma %B in (0.1, 0.35), one-bar %B change > 0, activity volume
  ratio 3/24 <= 1.2, fixed 6-traded-bar non-overlapping hold); ATR(14) on 4h, stop 2.0 ATR,
  take-profit 4.0 ATR, break-even at 2.0 ATR covering costs, risk 1% of equity, concentration cap
  25%, fees maker 0.5 / taker 0.5 bps, estimated half-spread slippage 0.5 bps per fill (1.0 bps
  one-way market cost, 0.5 bps limit exit cost); daily swaps/financing are not modeled and results
  exclude them.
- Secondary diagnostic hypotheses: the two families have positive pooled rank IC on the 24h forward
  return (the engine reports the pooled ridge IC; per-feature assertions are reported as a
  diagnostic gap if not computed).
- No threshold changes after a validation result. Model menu: one `ridge` config, diagnostic only.
- Honest training-period screening: the event shape was chosen after exploratory simulations on
  the strictly pre-validation period [2020-01-01, 2024-03-15), split into 2020-01-01..2022-09-01 and
  2022-09-01..2024-03-15, using the same engine simulator, risk profile and costs (no validation
  window was read). The selected base rule had net +2.00% (gross +6.54, 199 trades, Sharpe 0.40)
  in the first slice and +1.50% (gross +4.59, 140 trades, Sharpe 0.61) in the second; a 3-bar %B
  change variant was negative in the first slice and was not selected. Other event candidates
  explored in training (lower-band pierce fixed hold, RSI2 oversold in EMA200 uptrend, RSI14
  oversold turn, 3-bar ATR drop, ignition bar, SMA20 dry-up pullback) were negative or weaker in
  training; only this rule is carried into validation, as one logged trial. This training
  exploration is disclosed as extra search and is not counted in the engine's Deflated Sharpe trial
  count, so the DSR here is optimistic.
- Data decision: user authorized the `volume_ticks` proxy for OTC gold because free sources offer
  no real traded size (MT5 local history ~2 months; Dukascopy and HistData have only feed activity
  volume). Every result is labeled as built on tick/activity volume and may be distorted by it.

## Success criteria
All of the backtest's checks on the validation windows: net return after fees and slippage positive;
at least 100 trades; at least 60% of folds positive; break-even cost at least 2x the assumed 1.0 bps
one-way cost; Deflated Sharpe >= 0.95 with accumulated trials; maximum drawdown below the 15% ladder
level; beating at least 95% of 200 random-timing draws.

## Kill criteria
- Net return negative with at least 100 trades: the mechanism does not pay after costs; close the
  setup version rather than tuning thresholds.
- Break-even cost below the assumed 1.0 bps one-way cost with a positive gross return: the edge
  exists but is smaller than the spread.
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
- Bollinger %B: no in-repo pure formula beyond the FX case-study mean-reversion features
  (`case_studies/fx_pairs/03_financial_features.py` L362-L379, Bollinger %B and channel position);
  the 20-bar 2-sigma %B here follows that formula (Murphy 9.5) and is implemented from scratch.
  https://github.com/stefan-jansen/machine-learning-for-trading/blob/2ec9b73ca06df41e73d7764401c4d6374f2b33b7/case_studies/fx_pairs/03_financial_features.py#L362-L379
- Relative volume: `08_financial_features/01_price_volume_features.py` L968-L984;
  `case_studies/utils/feature_engineering.py` L243-L288.
  https://github.com/stefan-jansen/machine-learning-for-trading/blob/2ec9b73ca06df41e73d7764401c4d6374f2b33b7/08_financial_features/01_price_volume_features.py#L968-L984
- The scout found no XAUUSD/spot-metal case study in the book repository (only GC in
  `case_studies/cme_futures/`, daily cross-sectional futures), so barriers, folds and sizing follow
  the common protocol above.

## Preflight checks (ch06)
- [x] Timing: features use rolling windows over traded bars; the fixed-hold side is a forward count
  over past triggers only; no higher-timeframe alignment. The runner recomputes features and the
  signal on truncated histories.
- [x] Coverage: `trading-engine check-data XAUUSDc --stream bars_1m` reports 2435 validated days
  2020-01-01 .. 2026-08-31, 3,506,400 one-minute bars (tick/activity volume proxy, authorized);
  warnings for tick volume and closed-session zero-volume days are understood. This experiment reads
  [2022-09-01, 2026-09-01), validation 2024-03-15 .. 2026-08-31 (30 folds x 30D = 900 days). Holdout
  [2026-09-01, 2026-12-15) was never fetched or read.
- [x] Trading intensity: training slices had 140 free triggers in 2022-09-01..2024-03-15 and 199 in
  2020-01-01..2022-09-01; validation is expected to produce a similar order (>=100 trades).
- [x] Disclosed training screening as above; validation windows untouched before the backtest.

## Decision log
| date | setup_version | change | type (parameter / mechanic) | reason |
|------|---------------|--------|-----------------------------|--------|
| 2026-12-16 | v1 | initial setup: 4h long-only Bollinger lower-channel rebound event with fixed 6-bar hold | mechanic | seventh gold strategy of the run, event-driven mean reversion distinct from the six earlier gold rules |
| 2026-12-16 | v1 | parameters fixed before validation; one ridge baseline | parameter | pre-registered, no validation result read |

## Results
Model layer (run `83198a05f408`, 3 features, time-series 7D): mean rank IC **0.0003**, HAC t 0.01,
p 0.993, IC>0 in 44% of 129 weekly periods. The baseline interval includes zero.

Strategy layer (backtest `29e649918f7d`, 30 validation windows of `fwd_ret_24h`, 2024-03-15 ..
2026-08-31, 900 days): **166 trades**, net **+2.37%** compounded (annualized +0.96%), gross +6.74
USD, fees 0.72 + slippage 0.71 USD, hit rate 57.23%, expectancy +0.0320, average win 0.3094 /
average loss -0.3392, 17 skipped by minimum lot, Sharpe annualized +0.48, maximum drawdown 1.95%,
average exposure 2.85%. Positive folds **18/30**. Cost sweep: 0 bps +3.01%, 1 bps +2.37%, 2 bps
+1.58%, 5 bps -0.36%, 10 bps -3.45%, 20 bps -9.37%; break-even 4.49 bps (4.5x). Random timing:
beats **84%** of 200 draws (median -0.14%, 5-95% -3.55%..+3.90%); hold with same exposure +2.27%.
Deflated Sharpe **0.085** with 7 trials. Checks: net positive ok, min trades ok, positive folds ok,
cost multiple ok, DSR NO, drawdown ok, random timing NO. Verdict: **inconclusive** (candidate only,
not profitable). Volume is the authorized tick/activity proxy; the 1.0 bps one-way cost is an
estimated half-spread; swaps excluded. Training screening was disclosed and is not counted in the
engine DSR, so 0.085 is optimistic. Learned: the high hit rate did not compensate for low payoff and
modest timing alpha; trend latches remain stronger on gold in this sample.
