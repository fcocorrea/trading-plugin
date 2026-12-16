# gold_rolling_vwap_trend_4h

New strategy of the 2026-12-15 gold (XAUUSDc) discovery run. Single symbol (XAUUSDc, OTC CFD on the
`otc_cfd` market, Dukascopy 1-minute bid candles via `generic_bars_csv`), 4-hour decision bars,
long-only rule in a versioned setup (ML4T ch06-ch08). All 24 prior LINKUSDT experiments of this
workspace, the BTC strategies in `strategy-results.md`, and the three prior gold attempts
(`gold_regression_trend_volume_4h`, `gold_rsi_pullback_uptrend_1h`,
`gold_keltner_breakout_trend_4h`) were read first. No prior strategy uses a rolling volume-weighted
average price as the core trend state (the BTC VWAP rule faded a stretch from VWAP, the LINK flow
climax used VWAP only as a filter; the Keltner rule uses an EMA ± ATR band). Choice of frame: 4h
swing keeps the round-trip cost (~2 bps) small against the median 4h ATR (~0.44% of price) and lets
the 2 ATR / 4 ATR barriers run over multi-day gold trends.

## Hypothesis
When the close of a traded 4h gold bar is above the 40-traded-bar rolling volume-weighted typical
price, the VWAP slope over the last 6 traded bars is positive, and the last 3 bars' activity volume
is at least the 24-bar mean, transactions are being made above a rising volume-weighted consensus
and the long state persists until the close falls below the VWAP or its slope turns non-positive;
that latched long state has a positive net return after costs on the 30 validation windows.

## Economic mechanism
VWAP is the price around which the recent volume has actually changed hands: it is where the
average participant's inventory was built. In a gold uptrend driven by slow macro demand
(central-bank buying, real-rate expectations, ETF and futures positioning), institutions and
trend followers benchmark execution to the rolling VWAP and buy pullbacks toward it; while price
holds above a rising VWAP, the average holder is in profit and the supply coming from range
sellers is absorbed. A close below a flattening VWAP means the average transacted price stopped
rising and the marginal buyer has withdrawn. Relative activity volume above its norm on entry says
the move is participation rather than drift (edge_source: flow_predictability). Who is on the other
side: mean-reversion traders selling the extension and hedgers whose slow rebalancing supplies the
flow. Long-only because gold has secular positive demand and positive carry asymmetry.

## Pre-registration
Fixed before any validation window was run (2026-12-15):
- Confirmatory: the strategy's net return after costs on the 30 validation windows is positive, has
  at least 100 trades, is positive in at least 60% of folds, survives twice the assumed cost, has a
  Deflated Sharpe >= 0.95 with accumulated trials, maximum drawdown below the 15% ladder level, and
  beats 95% of the random-timing draws with the same exits.
- Parameters, not grid-searched on validation: indicators and thresholds are those written in
  `strategy.md` (VWAP rolling window 40 traded 4h bars on typical price weighted by activity volume,
  VWAP slope lag 6 traded bars, volume ratio 3/24 >= 1.0, long latch until close below VWAP or
  slope <= 0); ATR(14) on 4h, stop 2.0 ATR, take-profit 4.0 ATR, break-even at 2.0 ATR covering
  costs, risk 1% of equity, concentration cap 25%, fees maker 0.5 / taker 0.5 bps, estimated
  half-spread slippage 0.5 bps per fill (1.0 bps one-way market cost, 0.5 bps limit exit cost);
  daily swaps/financing are not modeled and results exclude them.
- Secondary diagnostic hypotheses: `rolling_vwap__vwap_dist_40_4h`, `rolling_vwap__vwap_slope_6_4h`
  and `volume_participation__vol_ratio_3_24_4h` have a positive rank IC on the 24h forward return.
  (The engine reports the pooled ridge IC; per-feature assertions are reported as a diagnostic gap
  if not computed.)
- No threshold changes after a validation result. Model menu: one `ridge` config, diagnostic only.
- Pre-validation frequency preflight on [2022-09-01, 2024-03-15) (no forward returns read): 4h bars
  3366, traded 2454; the selected 40-bar VWAP state (lag 6, volume ratio >= 1.0, latched) is active
  about 25% of executable bars with ~140 state runs over the pre-validation window (frequency scan
  printed the latched state around 180 runs including both gate variants; parameters fixed without
  changes before validation).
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
- VWAP distance primitive: `08_financial_features/01_price_volume_features.py` L1078-L1112 (rolling
  VWAP of typical price and close/VWAP distance). The book computes a 5-day VWAP of typical price;
  here the same typical-price volume weighting is applied to 40 traded 4h bars with a 6-bar slope
  from scratch.
  https://github.com/stefan-jansen/machine-learning-for-trading/blob/2ec9b73ca06df41e73d7764401c4d6374f2b33b7/08_financial_features/01_price_volume_features.py#L1078-L1112
- Relative volume: `08_financial_features/01_price_volume_features.py` L968-L984;
  `case_studies/utils/feature_engineering.py` L243-L288.
  https://github.com/stefan-jansen/machine-learning-for-trading/blob/2ec9b73ca06df41e73d7764401c4d6374f2b33b7/08_financial_features/01_price_volume_features.py#L968-L984
- The scout found no XAUUSD/spot-metal case study in the book repository (only GC in
  `case_studies/cme_futures/`, daily cross-sectional futures), so barriers, folds and sizing follow
  the common protocol above.

## Preflight checks (ch06)
- [x] Timing: features use rolling sums over traded bars; the latch is a forward recursion over
  past closes only; no higher-timeframe alignment. The runner recomputes features and the signal on
  truncated histories.
- [x] Coverage: `trading-engine check-data XAUUSDc --stream bars_1m` reports 2435 validated days
  2020-01-01 .. 2026-08-31, 3,506,400 one-minute bars (tick/activity volume proxy, authorized);
  warnings for tick volume and closed-session zero-volume days are understood. This experiment reads
  [2022-09-01, 2026-09-01), validation 2024-03-15 .. 2026-08-31 (30 folds x 30D = 900 days). Holdout
  [2026-09-01, 2026-12-15) was never fetched or read.
- [x] Trading intensity: pre-validation frequency scan on 2454 traded 4h bars
  ([2022-09-01, 2024-03-15), no returns read) shows the 40-bar VWAP state around a quarter of
  executable bars with well over 100 state runs; parameters fixed without changes. Expected
  re-entry after stops/take-profit while the latch stays on adds trades.

## Decision log
| date | setup_version | change | type (parameter / mechanic) | reason |
|------|---------------|--------|-----------------------------|--------|
| 2026-12-15 | v1 | initial setup: 4h long-only rolling VWAP trend latch written in `strategy.md` | mechanic | fourth gold strategy of the 2026-12-15 run, distinct volume-weighted indicator from prior LINK/BTC/gold experiments |
| 2026-12-15 | v1 | parameters fixed before validation; one ridge baseline | parameter | pre-registered, no validation result read |

## Results
Model layer (run `d73d7a5470d8`, latest run after the timestamp-column fix in `features.py`; the
earlier run `7cef4cdf3cc3` included the timestamp as a feature and is superseded): mean rank IC
**0.0384**, HAC t 0.93, p 0.352, IC>0 in 53% of 129 weekly periods (3 features, time-series 7D).
The baseline interval includes zero; no model-ladder climb was attempted.

Strategy layer (backtest `73a1dc5b22ca`, 30 validation windows of `fwd_ret_24h`, 2024-03-15 ..
2026-08-31, 900 days): **246 trades**, net **+10.86%** compounded (annualized +4.27%), gross +25.42
USD, fees 1.07 + slippage 0.96 USD, hit rate 45.93%, expectancy +0.0951, average win 0.5740 /
average loss -0.3119, 2 skipped by minimum lot, Sharpe annualized +1.38, maximum drawdown 1.10%,
average exposure 5.99%. Positive folds **19/30**. Cost sweep: 0 bps +11.75%, 1 bps +10.86%, 2 bps
+9.37%, 5 bps +6.87%, 10 bps +2.08%, 20 bps -7.67%; break-even 12.30 bps (12.3x). Random timing:
beats **88%** of 200 draws (median +7.43%, 5-95% +2.47%..+11.97%); hold with same exposure +4.84%.
Deflated Sharpe **0.881** with 4 trials. Checks: net positive ok, min trades ok, positive folds ok,
cost multiple ok, DSR NO, drawdown ok, random timing NO. Verdict: **inconclusive** (candidate only,
not profitable). Volume is the authorized tick/activity proxy; the 1.0 bps one-way cost is an
estimated half-spread; swaps are excluded. Learned: the rolling VWAP trend state was the strongest
rule of the run until the final HMA attempt, but still missed DSR and random-timing criteria.
