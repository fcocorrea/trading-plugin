# gold_bollinger_dollar_driver_4h

New strategy of the 2026-12-15/16 gold (XAUUSDc) discovery run. Single traded symbol (XAUUSDc, OTC
CFD on the `otc_cfd` market, Dukascopy 1-minute bid candles via `generic_bars_csv`) plus EURUSDc as
cross-asset context only, 4-hour decision bars, long-only rule in a versioned setup (ML4T
ch06-ch08). All 24 prior LINKUSDT experiments, the BTC strategies in `strategy-results.md`, and the
four prior gold attempts were read first. No prior strategy used Bollinger %B as the trend state or
a second asset (EURUSDc) as a dollar driver and rolling-correlation regime filter. Choice of frame:
4h swing keeps the round-trip cost (~2 bps) small against the median 4h ATR (~0.44% of price); gold
is quoted in dollars and responds to the same real-rate/Fed-expectations factor as EURUSD, so the
dollar pair is a natural external confirmation of a gold uptrend.

## Hypothesis
When a traded 4h gold close is in the upper part of its 20-bar 2-sigma Bollinger channel (%B > 0.7)
and %B has improved over the last 3 bars, the 3-bar activity volume is at least the 24-bar mean,
EURUSD's 6-traded-bar return is positive (dollar weakening) and the rolling 60-observation
correlation of gold and EURUSD 4h returns is above 0.2 (anti-dollar link intact), a gold long state
latched until %B falls below 0.5 or the correlation breaks below zero has positive net return after
costs on the 30 validation windows.

## Economic mechanism
Gold is denominated in dollars and is driven by real interest rates and Fed expectations together
with EURUSD: when the dollar weakens, the dollar price of gold tends to rise, and macro funds
express the same view in both markets, so EURUSD strength is a liquid, high-frequency confirmation
of the dollar tailwind behind a gold move. Bollinger %B above 0.7 with a positive 3-bar change says
gold is trading near the top of its recent volatility envelope while still improving relative to
it, i.e., the move is being built rather than mean-reverting inside the channel; activity volume
above its norm says participation is present rather than a thin print. The rolling correlation
window tests that the anti-dollar co-movement is intact: when gold and EURUSD decouple (correlation
at or below zero), the dollar driver is not transmitting and the strategy stands aside. Who is on
the other side: range and mean-reversion sellers fading the upper band and hedgers whose slow
rebalancing supplies the trend flow (edge_source: flow_predictability). Long-only because gold has
secular positive demand and positive carry asymmetry.

## Pre-registration
Fixed before any validation window was run (2026-12-15):
- Confirmatory: the strategy's net return after costs on the 30 validation windows is positive, has
  at least 100 trades, is positive in at least 60% of folds, survives twice the assumed cost, has a
  Deflated Sharpe >= 0.95 with accumulated trials, maximum drawdown below the 15% ladder level, and
  beats 95% of the random-timing draws with the same exits.
- Parameters, not grid-searched on validation: indicators and thresholds are those written in
  `strategy.md` (Bollinger 20-bar, 2-sigma, %B > 0.7 with 3-bar delta > 0, exit %B < 0.5; activity
  volume ratio 3/24 >= 1.0; EURUSD 6-traded-bar return > 0; gold-EURUSD 60-observation return
  correlation > 0.2 on entry and exit below 0); ATR(14) on 4h, stop 2.0 ATR, take-profit 4.0 ATR,
  break-even at 2.0 ATR covering costs, risk 1% of equity, concentration cap 25%, fees maker 0.5 /
  taker 0.5 bps, estimated half-spread slippage 0.5 bps per fill (1.0 bps one-way market cost,
  0.5 bps limit exit cost); daily swaps/financing are not modeled and results exclude them.
- Secondary diagnostic hypotheses: the three families have positive pooled rank IC on the 24h
  forward return (the engine reports the pooled ridge IC; per-feature assertions are reported as a
  diagnostic gap if not computed).
- No threshold changes after a validation result. Model menu: one `ridge` config, diagnostic only.
- Pre-validation frequency preflight on [2022-09-01, 2024-03-15) (no strategy returns read): gold 4h
  bars 3366, traded 2454; EURUSDc 4h traded 2477; exact close-timestamp join covers all 2454 gold
  traded rows. Gold-EURUSD 60-observation return correlation quantiles p05 0.107, median 0.568,
  p95 0.788; EURUSD 6-bar return quantiles p05 -0.786%, median 0.014%, p95 +0.890%. The selected
  latch has 51 entry cycles, active 36.8% of executable bars. Parameters fixed without changes.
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
- Bollinger bands / %B: no in-repo pure formula beyond the FX case-study mean-reversion features
  (`case_studies/fx_pairs/03_financial_features.py` L362-L379, Bollinger %B and channel position);
  the 20-bar 2-sigma %B here follows that formula (Murphy 9.5) and is implemented from scratch.
  https://github.com/stefan-jansen/machine-learning-for-trading/blob/2ec9b73ca06df41e73d7764401c4d6374f2b33b7/case_studies/fx_pairs/03_financial_features.py#L362-L379
- Relative volume: `08_financial_features/01_price_volume_features.py` L968-L984;
  `case_studies/utils/feature_engineering.py` L243-L288.
  https://github.com/stefan-jansen/machine-learning-for-trading/blob/2ec9b73ca06df41e73d7764401c4d6374f2b33b7/08_financial_features/01_price_volume_features.py#L968-L984
- Cross-asset correlation over returns is a standard rolling Pearson correlation of returns
  implemented from scratch in `features.py`; the book discusses cross-instrument structural features
  in `08_financial_features/03_structural_cross_instrument_features.py` but the scout found no
  in-repo rolling gold-FX return-correlation helper to cite.
- The scout found no XAUUSD/spot-metal case study in the book repository (only GC in
  `case_studies/cme_futures/`, daily cross-sectional futures), so barriers, folds and sizing follow
  the common protocol above.

## Data
Traded asset: XAUUSDc (gold vs USD OTC CFD, Exness cent-account symbol; Dukascopy XAUUSD 1-minute
bid candles, free source) via `generic_bars_csv`, 4h time bars. `check-data XAUUSDc --stream bars_1m`:
2435 validated days 2020-01-01 .. 2026-08-31, 3,506,400 one-minute bars (tick/activity volume proxy,
authorized), warnings on tick volume and closed-session zero-volume days understood. Evaluation
[2022-09-01, 2026-09-01), validation 2024-03-15 .. 2026-08-31 (30 folds x 30D = 900 days); holdout
[2026-09-01, 2026-12-15) sealed and never fetched or read.

Cross-asset reference (context only, never traded or simulated): EURUSDc, Dukascopy EURUSD 1-minute
bid candles, same 24x5 OTC session and `generic_bars_csv` source, stored and validated as
`check-data EURUSDc --stream bars_1m`: 1461 days 2022-09-01 .. 2026-08-31, 2,103,840 one-minute bars
(tick/activity volume proxy, not used in features). The reference covers the same period as the
traded asset up to the holdout boundary and is never loaded past the last timestamp of the received
gold bars.

## Expected risks
- The dollar-gold correlation is unstable; safe-haven or central-bank episodes can make gold rally
  while EURUSD falls, and the filter will sit out or exit early.
- Bollinger %B above 0.7 can mark an exhausted extension rather than a trend start, and the 3-bar
  rise condition can keep the state off during steady band walks.
- EURUSD 6-bar momentum and the correlation regime can lag the gold move; entry filters on two
  time-varying signals add degrees of freedom and can cut the sample.
- Volume is Dukascopy's OTC feed activity (not real traded size); the participation filter can be
  distorted by feed update rates.
- Results exclude daily CFD swaps/financing; the spread is an estimated 1.0 bps one-way cost.

## Preflight checks (ch06)
- [x] Timing: gold features use rolling windows over traded bars; the correlation and EURUSD
  returns are computed on the reference series truncated to the received gold bars' last timestamp
  and joined by close timestamp; the latch is a forward recursion over past closes only. The runner
  recomputes features and the signal on truncated histories (including the correlation columns).
- [x] Coverage: both assets validated as above; EURUSDc 4h traded 2477 vs gold 2454 in the
  preflight window, exact close-timestamp join covers all 2454 gold traded rows (no missing).
- [x] Trading intensity: pre-validation latch has 51 entry cycles in 2454 traded 4h bars
  ([2022-09-01, 2024-03-15), no strategy returns read), active 36.8% of executable bars; parameters
  fixed without changes. Expected re-entry after stops/take-profit while the latch stays on adds
  trades.

## Decision log
| date | setup_version | change | type (parameter / mechanic) | reason |
|------|---------------|--------|-----------------------------|--------|
| 2026-12-15 | v1 | initial setup: 4h long-only Bollinger %B latch with EURUSD dollar-driver and correlation-regime filter | mechanic | fifth gold strategy of the 2026-12-15 run, first cross-asset context experiment (references plugin commit cc2d32d) |
| 2026-12-15 | v1 | parameters fixed before validation; one ridge baseline | parameter | pre-registered, no validation result read |

## Results
Model layer (run `69a899aa4352`, 5 features, time-series 7D): mean rank IC **0.0237**, HAC t 0.65,
p 0.519, IC>0 in 53% of 129 weekly periods. The baseline interval includes zero.

Strategy layer (backtest `2515e12264ec`, 30 validation windows of `fwd_ret_24h`, 2024-03-15 ..
2026-08-31, 900 days): **157 trades**, net **+4.07%** compounded (annualized +1.63%), gross +10.36
USD, fees 0.67 + slippage 0.61 USD, hit rate 43.95%, expectancy +0.0578, average win 0.5414 /
average loss -0.3214, 0 skipped by minimum lot, Sharpe annualized +0.75, maximum drawdown 0.99%,
average exposure 3.35%. Positive folds **15/30**. Cost sweep: 0 bps +4.59%, 1 bps +4.07%, 2 bps
+3.49%, 5 bps +1.92%, 10 bps -0.61%, 20 bps -5.92%; break-even 8.45 bps (8.5x). Random timing:
beats **55%** of 200 draws (median +3.69%, 5-95% +0.30%..+7.71%); hold with same exposure +2.68%.
Deflated Sharpe **0.310** with 5 trials. Checks: net positive ok, min trades ok, positive folds NO,
cost multiple ok, DSR NO, drawdown ok, random timing NO. Verdict: **inconclusive** (weak candidate,
not profitable). Volume is the authorized tick/activity proxy; the 1.0 bps one-way cost is an
estimated half-spread; swaps excluded; EURUSDc reference context only. Learned: the EURUSD driver
and correlation filter reduced exposure and performance versus the plain VWAP/Keltner gold trend
states.
