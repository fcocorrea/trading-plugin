# gold_hma_trend_volume_4h

New strategy of the 2026-12-16 gold (XAUUSDc) discovery run. Single symbol (XAUUSDc, OTC CFD on the
`otc_cfd` market, Dukascopy 1-minute bid candles via `generic_bars_csv`), 4-hour decision bars,
long-only rule in a versioned setup (ML4T ch06-ch08). All 24 prior LINKUSDT experiments, the BTC
strategies in `strategy-results.md`, and the seven prior gold attempts were read first. No prior
strategy uses a Hull Moving Average; the closest trend lines are EMA/VWAP/Keltner/Ichimoku/Triple
EMA, all of which are either simple/weighted means of closes with different lag or bands around an
EMA. The HMA is a lag-reduced weighted moving average (WMA(sqrt(n)) of 2*WMA(n/2) - WMA(n)) and is
implemented from scratch.

## Hypothesis
When a traded 4h gold close is above its 24-traded-bar Hull Moving Average and the HMA has risen
over the last 6 traded bars (one trading day) while the last 3 bars' activity volume is at least the
24-bar mean, the long state persists until a close falls below the HMA; that latched long state has
a positive net return after costs on the 30 validation windows.

## Economic mechanism
Gold's macro uptrend is driven by slow price-insensitive demand (central-bank buying, real-rate
expectations, ETF and futures positioning). A low-lag weighted average of the last four trading
days sits close to the speed at which that demand shifts the trend; when price leads a rising HMA it
means recent closes are stronger than the lag-reduced consensus and trend-followers/macro hedgers
who are underweight must transact against the move. Activity volume above its recent norm confirms
that the move is participation, not drift. A close below the HMA marks the short-term consensus
lost; the harness re-enters while the state stays on (edge_source: flow_predictability). Who is on
the other side: range and mean-reversion sellers fading the move, and hedgers whose slow
rebalancing supplies the flow. Long-only because gold has secular positive demand and positive
carry asymmetry.

## Pre-registration
Fixed before the validation run (2026-12-16):
- Confirmatory: the strategy's net return after costs on the 30 validation windows is positive, has
  at least 100 trades, is positive in at least 60% of folds, survives twice the assumed cost, has a
  Deflated Sharpe >= 0.95 with accumulated trials, maximum drawdown below the 15% ladder level, and
  beats 95% of the random-timing draws with the same exits.
- Parameters, not grid-searched on validation: indicators and thresholds are those written in
  `strategy.md` (HMA length 24 traded 4h bars, HMA slope lag 6 traded bars, volume ratio 3/24 >= 1.0,
  long latch until close below HMA); ATR(14) on 4h, stop 2.0 ATR, take-profit 4.0 ATR, break-even
  at 2.0 ATR covering costs, risk 1% of equity, concentration cap 25%, fees maker 0.5 / taker 0.5
  bps, estimated half-spread slippage 0.5 bps per fill (1.0 bps one-way market cost, 0.5 bps limit
  exit cost); daily swaps/financing are not modeled and results exclude them.
- Secondary diagnostic hypotheses: the two families have positive pooled rank IC on the 24h forward
  return (the engine reports the pooled ridge IC; per-feature assertions are reported as a
  diagnostic gap if not computed).
- No threshold changes after a validation result. Model menu: one `ridge` config, diagnostic only.
- Honest training-period screening (disclosed extra search, not counted in the engine DSR trial
  count): after the seven earlier gold strategies, HMA lengths 16/24/32/40 and KAMA(8/10/14) trend
  latches were simulated on [2020-01-01, 2024-03-15) split into 2020-01-01..2022-09-01 and
  2022-09-01..2024-03-15 with the same simulator, risk profile and costs (no validation window
  read). HMA24 was the only candidate positive in both slices with a consistent slope
  (+0.08% net / gross +2.53, Sharpe 0.02 in the first slice; +1.45% net / gross +4.38, Sharpe 0.63
  in the second; 236 and 129 trades). HMA16/32/40 and the KAMA variants were weaker or changed sign
  between slices; HMA24 is carried into validation as one logged trial.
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
- Relative volume: `08_financial_features/01_price_volume_features.py` L968-L984;
  `case_studies/utils/feature_engineering.py` L243-L288.
  https://github.com/stefan-jansen/machine-learning-for-trading/blob/2ec9b73ca06df41e73d7764401c4d6374f2b33b7/08_financial_features/01_price_volume_features.py#L968-L984
- The scout found no Hull Moving Average formula in the book repository; the standard Hull (2005)
  definition WMA(sqrt(n))(2*WMA(n/2) - WMA(n)) is implemented from scratch with causal weighted
  windows.
- The scout found no XAUUSD/spot-metal case study in the book repository (only GC in
  `case_studies/cme_futures/`, daily cross-sectional futures), so barriers, folds and sizing follow
  the common protocol above.

## Preflight checks (ch06)
- [x] Timing: features use weighted rolling windows over traded bars; the latch is a forward
  recursion over past closes only; no higher-timeframe alignment. The runner recomputes features
  and the signal on truncated histories.
- [x] Coverage: `trading-engine check-data XAUUSDc --stream bars_1m` reports 2435 validated days
  2020-01-01 .. 2026-08-31, 3,506,400 one-minute bars (tick/activity volume proxy, authorized);
  warnings for tick volume and closed-session zero-volume days are understood. This experiment reads
  [2022-09-01, 2026-09-01), validation 2024-03-15 .. 2026-08-31 (30 folds x 30D = 900 days). Holdout
  [2026-09-01, 2026-12-15) was never fetched or read.
- [x] Trading intensity: training slices had 236 trades in 2020-01-01..2022-09-01 and 129 trades in
  2022-09-01..2024-03-15; validation is expected to be in the same order (>=100 trades).
- [x] Disclosed training screening as above; validation windows untouched before the backtest.

## Decision log
| date | setup_version | change | type (parameter / mechanic) | reason |
|------|---------------|--------|-----------------------------|--------|
| 2026-12-16 | v1 | initial setup: 4h long-only Hull Moving Average trend latch written in `strategy.md` | mechanic | eighth and final gold strategy of the run, fresh low-lag trend indicator |
| 2026-12-16 | v1 | parameters fixed before validation; one ridge baseline | parameter | pre-registered, no validation result read |

## Results
Model layer (run `0f59ee134fee`, 3 features, time-series 7D): mean rank IC **0.0739**, HAC t 2.30,
p 0.023, IC>0 in 61% of 129 weekly periods (the strongest baseline IC of the gold run).

Strategy layer (backtest `113c1d411c19`, 30 validation windows of `fwd_ret_24h`, 2024-03-15 ..
2026-08-31, 900 days): **214 trades**, net **+8.06%** compounded (annualized +3.19%), gross +19.34
USD, fees 0.93 + slippage 0.90 USD, hit rate 50.93%, expectancy +0.0818, average win 0.3392 /
average loss -0.1854, 4 skipped by minimum lot, Sharpe annualized +1.53, maximum drawdown 0.85%,
average exposure 3.04%. Positive folds **22/30**. Cost sweep: 0 bps +9.01%, 1 bps +8.06%, 2 bps
+6.79%, 5 bps +4.37%, 10 bps +0.31%, 20 bps -7.82%; break-even 10.41 bps (10.4x). Random timing:
beats **98%** of 200 draws (median +2.89%, 5-95% -0.94%..+7.35%); hold with same exposure +2.43%.
Deflated Sharpe **0.940** with 8 trials. Checks: net positive ok, min trades ok, positive folds ok,
cost multiple ok, DSR NO (0.940 < 0.95), drawdown ok, random timing ok. Verdict: **inconclusive**
(strongest candidate, 6/7 criteria; not profitable under the criteria). Volume is the authorized
tick/activity proxy; the 1.0 bps one-way cost is an estimated half-spread; swaps excluded. Honest
trial caveat: HMA24 was selected on pre-validation training slices and that extra search is not
counted in the engine DSR, so 0.940 is optimistic; a frozen-pipeline test on new months is the next
evidence.
