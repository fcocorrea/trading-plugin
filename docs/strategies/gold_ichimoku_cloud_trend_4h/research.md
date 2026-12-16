# gold_ichimoku_cloud_trend_4h

New strategy of the 2026-12-15/16 gold (XAUUSDc) discovery run. Single symbol (XAUUSDc, OTC CFD on
the `otc_cfd` market, Dukascopy 1-minute bid candles via `generic_bars_csv`), 4-hour decision bars,
long-only rule in a versioned setup (ML4T ch06-ch08). All 24 prior LINKUSDT experiments, the BTC
strategies in `strategy-results.md`, the cross-asset experiment and the five prior gold attempts
were read first. No prior strategy uses Ichimoku Kinko Hyo (Tenkan-sen, Kijun-sen, causal Senkou
cloud); the closest channels are Bollinger-standard-deviation bands, Donchian high/low windows and
Keltner EMA ± ATR bands, none of which uses midpoint equilibrium lines or forward-plotted but
causally shifted spans. Choice of frame: 4h swing keeps the round-trip cost (~2 bps) small against
the median 4h ATR (~0.44% of price) and lets the 2 ATR / 4 ATR barriers run over multi-day gold
trends.

## Hypothesis
When the close of a traded 4h gold bar is above the causal Ichimoku cloud top (Senkou A/B computed
from spans 26 bars earlier), Tenkan-sen (9-bar midpoint) is above Kijun-sen (26-bar midpoint), and
the last 3 bars' activity volume is at least the 24-bar mean, the long state persists until a close
falls below Kijun-sen; that latched long state has a positive net return after costs on the 30
validation windows.

## Economic mechanism
Ichimoku midpoints are the balance points of recent high-low ranges: Kijun-sen is where the market
agreed over about four trading days, Tenkan-sen where it agreed over the last day and a half, and
the cloud is the equilibrium zone projected from past spans. In a gold uptrend driven by slow macro
demand (central-bank buying, real-rate expectations, ETF and futures positioning), price holding
above the cloud while the short midpoint leads the medium midpoint means every recent buyer is in
profit and the equilibrium points are rising; pullbacks toward the cloud are absorbed rather than
breaking the structure. A close below Kijun-sen marks the medium-term equilibrium lost. Activity
volume above its recent norm on entry says the move is participation rather than thin drift
(edge_source: flow_predictability). Who is on the other side: range and mean-reversion sellers
fading the move above the cloud, and hedgers whose slow rebalancing supplies the trend flow.
Long-only because gold has secular positive demand and positive carry asymmetry.

## Pre-registration
Fixed before any validation window was run (2026-12-15):
- Confirmatory: the strategy's net return after costs on the 30 validation windows is positive, has
  at least 100 trades, is positive in at least 60% of folds, survives twice the assumed cost, has a
  Deflated Sharpe >= 0.95 with accumulated trials, maximum drawdown below the 15% ladder level, and
  beats 95% of the random-timing draws with the same exits.
- Parameters, not grid-searched on validation: standard Ichimoku 9/26/52 settings and the sign-only
  thresholds written in `strategy.md` (`tenkan_kijun_spread_4h > 0`, `kumo_dist_4h > 0`, volume ratio
  3/24 >= 1.0, exit `price_kijun_dist_4h < 0`); ATR(14) on 4h, stop 2.0 ATR, take-profit 4.0 ATR,
  break-even at 2.0 ATR covering costs, risk 1% of equity, concentration cap 25%, fees maker 0.5 /
  taker 0.5 bps, estimated half-spread slippage 0.5 bps per fill (1.0 bps one-way market cost,
  0.5 bps limit exit cost); daily swaps/financing are not modeled and results exclude them.
- Secondary diagnostic hypotheses: the three families have positive pooled rank IC on the 24h
  forward return (the engine reports the pooled ridge IC; per-feature assertions are reported as a
  diagnostic gap if not computed).
- No threshold changes after a validation result. Model menu: one `ridge` config, diagnostic only.
- Pre-validation frequency preflight on [2022-09-01, 2024-03-15) (no returns read): 4h bars 3366,
  traded 2454; the selected cloud + Tenkan/Kijun + volume latch has 41 entry cycles, mean hold
  20.5 traded bars, median 13 bars, active 31.4% of executable bars. Parameters fixed without
  changes.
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
- Ichimoku Kinko Hyo (Tenkan/Kijun midpoints and Senkou spans shifted 26 bars) has no in-repo
  formula in the book repository; the standard 9/26/52 definition is implemented from scratch and
  its cloud uses only past spans (backward shift), so it is causal.
- The scout found no XAUUSD/spot-metal case study in the book repository (only GC in
  `case_studies/cme_futures/`, daily cross-sectional futures), so barriers, folds and sizing follow
  the common protocol above.

## Preflight checks (ch06)
- [x] Timing: features use rolling high/low windows and a backward shift of past spans; the latch
  is a forward recursion over past closes only. The runner recomputes features and the signal on
  truncated histories.
- [x] Coverage: `trading-engine check-data XAUUSDc --stream bars_1m` reports 2435 validated days
  2020-01-01 .. 2026-08-31, 3,506,400 one-minute bars (tick/activity volume proxy, authorized);
  warnings for tick volume and closed-session zero-volume days are understood. This experiment reads
  [2022-09-01, 2026-09-01), validation 2024-03-15 .. 2026-08-31 (30 folds x 30D = 900 days). Holdout
  [2026-09-01, 2026-12-15) was never fetched or read.
- [x] Trading intensity: pre-validation latch has 41 entry cycles in 2454 traded 4h bars
  ([2022-09-01, 2024-03-15), no returns read), active 31.4% of executable bars, mean hold 20.5
  bars; parameters fixed without changes. Expected re-entry after stops/take-profit while the latch
  stays on adds trades.

## Decision log
| date | setup_version | change | type (parameter / mechanic) | reason |
|------|---------------|--------|-----------------------------|--------|
| 2026-12-15 | v1 | initial setup: 4h long-only Ichimoku cloud trend latch written in `strategy.md` | mechanic | sixth gold strategy of the 2026-12-15 run, unused indicator family |
| 2026-12-15 | v1 | parameters fixed before validation; one ridge baseline | parameter | pre-registered, no validation result read |

## Results
Model layer (run `8e95ab8c84fa`, 4 features, time-series 7D): mean rank IC **0.0692**, HAC t 1.93,
p 0.055, IC>0 in 56% of 129 weekly periods. The baseline interval includes zero.

Strategy layer (backtest `670f4aacdec9`, 30 validation windows of `fwd_ret_24h`, 2024-03-15 ..
2026-08-31, 900 days): **237 trades**, net **+7.64%** compounded (annualized +3.03%), gross +18.71
USD, fees 1.04 + slippage 0.95 USD, hit rate 47.68%, expectancy +0.0706, average win 0.5221 /
average loss -0.3409, 3 skipped by minimum lot, Sharpe annualized +1.09, maximum drawdown 1.22%,
average exposure 5.38%. Positive folds **16/30**. Cost sweep: 0 bps +8.40%, 1 bps +7.64%, 2 bps
+6.58%, 5 bps +3.92%, 10 bps +0.17%, 20 bps -9.14%; break-even 10.10 bps (10.1x). Random timing:
beats **52%** of 200 draws (median +7.56%, 5-95% +2.17%..+12.43%); hold with same exposure +4.33%.
Deflated Sharpe **0.659** with 6 trials. Checks: net positive ok, min trades ok, positive folds NO,
cost multiple ok, DSR NO, drawdown ok, random timing NO. Verdict: **inconclusive** (candidate only,
not profitable). Volume is the authorized tick/activity proxy; the 1.0 bps one-way cost is an
estimated half-spread; swaps excluded. Learned: Ichimoku added gross return but no timing alpha
against its own random rotations.
