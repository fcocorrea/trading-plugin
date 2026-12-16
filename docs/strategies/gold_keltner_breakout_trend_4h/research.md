# gold_keltner_breakout_trend_4h

New strategy of the 2026-12-15 gold (XAUUSDc) discovery run. Single symbol (XAUUSDc, OTC CFD on the
`otc_cfd` market, Dukascopy 1-minute bid candles via `generic_bars_csv`), 4-hour decision bars,
long-only rule in a versioned setup (ML4T ch06-ch08). All 24 prior LINKUSDT experiments of this
workspace, the BTC experiments recorded in `strategy-results.md`, and the first two gold attempts
(`gold_regression_trend_volume_4h` and `gold_rsi_pullback_uptrend_1h`) were read first. This rule
differs from all of them: no prior strategy uses a Keltner channel (EMA ± ATR band) or a latched
breakout whose exit is the close falling below the EMA middle line; the Bollinger squeeze uses
standard-deviation bands after a bandwidth compression and exits on the 20-bar mean, Donchian uses
a high/low channel and the opposite extreme, and the triple-EMA rule uses a three-EMA stack without
bands. Choice of frame: gold's persistent bull phases are built from multi-day bursts, and a 4h
swing state lets the 2 ATR / 4 ATR barriers run while keeping the estimated round-trip cost (~2 bps)
small against the median 4h ATR (~0.44% of price).

## Hypothesis
When the close of a traded 4h gold bar breaks above the Keltner upper band (EMA10 + 1.2 × ATR10)
with the last 3 bars' activity volume at least the 24-bar mean, the upward burst tends to persist
until the close falls back below the EMA10 middle line; staying long during that latched state has a
positive net return after costs on the 30 validation windows.

## Economic mechanism
Gold's macro uptrend is driven by slow, price-insensitive demand (central-bank buying, real-rate
expectations, ETF and futures positioning). When that demand arrives in size, price has to move far
enough above its recent EMA to clear resting offers across the recent range; a close beyond the
volatility-adjusted Keltner band on activity above its norm is the visible footprint of that
demand outpacing the range, not of noise inside it. Liquidity providers and range sellers stepping
in against the breakout become the fuel as the move continues; the EMA10 middle line is the
short-term consensus cost that, once lost, signals the burst is over (Murphy's channel/volatility
breakout reading; edge_source: flow_predictability). Who is on the other side: range traders and
mean-reversion sellers fading a move they see as extended, and hedgers whose slow rebalancing keeps
the trend alive. Long-only because gold has secular positive demand and positive carry asymmetry:
shorting upside bursts fights the structural drift.

## Pre-registration
Fixed before any validation window was run (2026-12-15):
- Confirmatory: the strategy's net return after costs on the 30 validation windows is positive, has
  at least 100 trades, is positive in at least 60% of folds, survives twice the assumed cost, has a
  Deflated Sharpe >= 0.95 with accumulated trials, maximum drawdown below the 15% ladder level, and
  beats 95% of the random-timing draws with the same exits.
- Parameters, not grid-searched on validation: indicators and thresholds are those written in
  `strategy.md` (EMA span 10, ATR period 10 simple true-range mean, band multiple 1.2, volume ratio
  3/24 >= 1.0, long latch until close below EMA10); ATR(14) on 4h, stop 2.0 ATR, take-profit 4.0
  ATR, break-even at 2.0 ATR covering costs, risk 1% of equity, concentration cap 25%, fees maker 0.5
  / taker 0.5 bps, estimated half-spread slippage 0.5 bps per fill (1.0 bps one-way market cost,
  0.5 bps limit exit cost); daily swaps/financing are not modeled and results exclude them.
- Secondary diagnostic hypotheses: `keltner_breakout__keltner_upper_dist_4h`,
  `keltner_breakout__ema_dist_10_4h` and `volume_participation__vol_ratio_3_24_4h` have a positive
  rank IC on the 24h forward return. (The engine reports the pooled ridge IC; per-feature assertions
  are reported as a diagnostic gap if not computed.)
- No threshold changes after a validation result. Model menu: one `ridge` config, diagnostic only.
- Pre-validation frequency preflight on [2022-09-01, 2024-03-15) (no forward returns read): 4h bars
  3366, traded 2454; the selected Keltner(10, ATR10, 1.2×, volume ratio >= 1.0) latch has 53 entry
  cycles, mean hold 12.9 traded 4h bars, median 12 bars, and is active 25.8% of traded bars;
  parameters fixed without changes.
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
- ATR true range and rolling mean: `19_risk_management/02_exit_strategies.py` L141-L156 (`atr_14`;
  TR formula also in `07_defining_the_learning_task/03_label_methods.py` L829-L864).
  https://github.com/stefan-jansen/machine-learning-for-trading/blob/2ec9b73ca06df41e73d7764401c4d6374f2b33b7/19_risk_management/02_exit_strategies.py#L141-L156
- Relative volume: `08_financial_features/01_price_volume_features.py` L968-L984;
  `case_studies/utils/feature_engineering.py` L243-L288.
  https://github.com/stefan-jansen/machine-learning-for-trading/blob/2ec9b73ca06df41e73d7764401c4d6374f2b33b7/08_financial_features/01_price_volume_features.py#L968-L984
- Keltner channel (EMA ± multiple of ATR) has no in-repo formula in the book repository; it is
  implemented from scratch from the standard channel definition using the book's ATR primitive.
- The scout found no XAUUSD/spot-metal case study in the book repository (only GC in
  `case_studies/cme_futures/`, daily cross-sectional futures), so barriers, folds and sizing follow
  the common protocol above.

## Preflight checks (ch06)
- [x] Timing: features use rolling windows over traded bars; the latch is a forward recursion over
  past closes only; no higher-timeframe alignment. The runner recomputes features and the signal on
  truncated histories.
- [x] Coverage: `trading-engine check-data XAUUSDc --stream bars_1m` reports 2435 validated days
  2020-01-01 .. 2026-08-31, 3,506,400 one-minute bars (tick/activity volume proxy, authorized);
  warnings for tick volume and closed-session zero-volume days are understood. This experiment reads
  [2022-09-01, 2026-09-01), validation 2024-03-15 .. 2026-08-31 (30 folds x 30D = 900 days). Holdout
  [2026-09-01, 2026-12-15) was never fetched or read.
- [x] Trading intensity: pre-validation latch has 53 entry cycles in 2454 traded 4h bars
  ([2022-09-01, 2024-03-15), no returns read), active 25.8% of traded bars, mean hold 12.9 bars;
  parameters fixed without changes. Expected re-entry after stops/take-profit while the latch stays
  on adds trades.

## Decision log
| date | setup_version | change | type (parameter / mechanic) | reason |
|------|---------------|--------|-----------------------------|--------|
| 2026-12-15 | v1 | initial setup: 4h long-only Keltner breakout latch written in `strategy.md` | mechanic | third gold strategy of the 2026-12-15 run, distinct indicator from prior LINK/BTC/gold experiments |
| 2026-12-15 | v1 | parameters fixed before validation; one ridge baseline | parameter | pre-registered, no validation result read |

## Results
Model layer (run `b6746bb95c87`, latest run after the timestamp-column fix in `features.py`; the
earlier run `67a096c99423` included the timestamp as a feature and is superseded): mean rank IC
**0.0224**, HAC t 0.72, p 0.472, IC>0 in 48% of 129 weekly periods (3 features, time-series 7D).
The baseline interval includes zero; no model-ladder climb was attempted.

Strategy layer (backtest `e2a014035389`, 30 validation windows of `fwd_ret_24h`, 2024-03-15 ..
2026-08-31, 900 days): **163 trades**, net **+5.99%** compounded (annualized +2.39%), gross +14.54
USD, fees 0.71 + slippage 0.65 USD, hit rate 44.17%, expectancy +0.0808, average win 0.4917 /
average loss -0.2442, 0 skipped by minimum lot, Sharpe annualized +1.12, maximum drawdown 0.88%,
average exposure 3.40%. Positive folds **17/30**. Cost sweep: 0 bps +6.65%, 1 bps +5.99%, 2 bps
+5.18%, 5 bps +3.39%, 10 bps +0.29%, 20 bps -6.39%; break-even 10.31 bps (10.3x). Random timing:
beats **74%** of 200 draws (median +4.19%, 5-95% +0.17%..+8.25%); hold with same exposure +2.72%.
Deflated Sharpe **0.862** with 3 trials. Checks: net positive ok, min trades ok, positive folds NO,
cost multiple ok, DSR NO, drawdown ok, random timing NO. Verdict: **inconclusive** (candidate only,
not profitable). Volume is the authorized tick/activity proxy; the 1.0 bps one-way cost is an
estimated half-spread; swaps are excluded. Learned: long-only gold trend latching works gross of
costs, but fold consistency and random-timing control are the binding constraints.
