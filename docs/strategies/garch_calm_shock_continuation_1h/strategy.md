---
status: inconclusive
signature: return standardized by a frozen GARCH(1,1) one-step volatility forecast crossing a shock threshold from a calm regime + volume expansion; shock direction; barrier or time exit
style: day trading
timeframe: 1h
assets: [BTCUSDT]
volume: real
trials: 2  # ridge baseline, 1 backtest (the engine counted 25 logged backtests on BTCUSDT for the Deflated Sharpe)
---
# garch_calm_shock_continuation_1h

## Description
Information shock out of a calm regime, measured with a volatility model instead of a fixed ATR multiple (quant-method
`GARCH`). An hourly return is divided by the volatility the GARCH(1,1) forecast expected for that hour; a standardized
return of 3 or more, when the forecast sat at or below its weekly median and volume is at least 1.5 times the last day's,
is a surprise: new information that the market has not yet priced. The trade continues in the direction of the shock
(underreaction and the amplification of stops and volatility-targeting flows).

The GARCH is not a directional signal: it only says how surprising the move is. Direction comes from the shock and volume
confirms it. It differs from `marubozu_*` and `breakout_*` in that the reference is the model's expectation conditional
on the regime, not a range or an ATR.

Who is on the other side: liquidity providers quoting for the calm regime and traders positioned for it. Why it can
persist: gradual incorporation of news and forced repositioning. Why it fails: a shock in a calm market is often a
liquidation spike that fully reverses.

## Features (the X axis)
1h bars stamped with their close time, returns in bps.

| Feature | Lookback (1h bars) | Why the progression, not the level |
|---|---|---|
| `garch_z` = r[t] / sigma[t] | recursion since the first bar, memory about 1/(1-alpha-beta) = 23 bars | How surprising the hour is for the volatility the model carried into it, not the raw move. |
| `garch_sigma_ratio_168` = sigma[t] / median of sigma over 168 bars | 168 | Whether the market was calm against its own week before the shock. |
| `volume_ratio_1_24` | 1 vs 24 | Participation behind the shock. |

GARCH parameters (frozen): omega 196.665707, alpha 0.189950, beta 0.766157 (returns in bps), the Gaussian maximum-likelihood fit
on BTCUSDT 1h bars from 2023-10-01 to 2024-05-08 (5,302 returns), the data that precedes the first validation window of every
fold, so no validation window enters the fit. Persistence 0.956. The recursion only runs forward from the unconditional
variance (the filtered forecast, never a smoothed one) and is rerun on truncated histories by the causality checks.

## Rules
At the close of bar t (fill at the next open), when `garch_sigma_ratio_168 <= 1.0` and `volume_ratio_1_24 >= 1.5`:
- Long if `garch_z >= 3.0`.
- Short if `garch_z <= -3.0`.

Exit: ATR stop 2.0 and target 3.0 from the risk profile; the wanted side lasts at most 12 bars and goes flat as soon as the
approximate barrier levels are touched; a new trigger inside the window is ignored.

Pre-registered parameters (not tuned on returns): shock 3.0, calm ratio 1.0 against the 168-bar median, volume 1.5, hold 12.
Entry counts on the 900 validation days (frequency only, no returns): shock 2.5 and 3.0, calm or not, volume 1.0 or 1.5 gave
from 106 to 521 events; shock 3.0 with calm and volume 1.5 (161 events, 160 after the 12-bar hold) was fixed.

## Data
BTCUSDT USD-M perpetual, Binance `aggTrades` (real volume), 2023-10-01 to 2026-12-10; sealed holdout [2026-10-26, 2026-12-11);
walk-forward train 60D / validation 30D / 30 folds (900 validation days). Costs: fees 0, half spread 1.0 bps (assumption).
Account 10,000 USD, 1% risk per trade, 25% concentration cap.

## Expected risks
- Liquidation spikes that reverse; stale GARCH parameters in later regimes; clustered shocks; fat tails make the Gaussian z
  look rarer than it is; costs paid on every trade; funding excluded.

## Conclusions

Verdict: **inconclusive**. It passes 6 of 7 criteria and fails only the Deflated Sharpe: a Sharpe of 0.89 over about 2.5 years cannot reach 0.95 whatever the trial count. It is not called profitable.

- Signal diagnostic (ridge baseline, 30 folds, 12h forward return): mean rank IC +0.0507, HAC t 3.25, p 0.001, positive in 56% of days. The GARCH features carry a significant linear signal on the hourly diagnostic, and the traded event is a rare, extreme subset of it.
- Backtest (run dce3b75e4fa9), 30 validation windows of 30 days (2024-05-09 to 2026-10-25), 10,000 USD account: 162 trades, 0 skipped by lot. Net return +6.70% compounded (windows compound from a fresh 10,000 each, not one continuous equity path), 18 of 30 windows positive (60%, exactly the minimum; 2 further windows had no trades); hit rate 51.2%, expectancy +4.07 USD, average win 33.57 / loss -26.93; annualized Sharpe 0.89; max drawdown 1.95% (worst inside a single window); average exposure 1.19%. Projected to one year: +2.66%.
- Windows: the first 20 (2024-05-09 to 2025-12-29): +3.79%; the last 10, already seen by earlier strategies: +2.81%. Both halves are positive.
- Costs: slippage 68.45 USD on a gross of +727.00 USD. Net at 0 bps +7.44%, 1 bps +6.70%, 2 bps +5.50%, 5 bps +2.96%, 10 bps -0.74%. Break-even 8.91 bps (8.9x the assumed 1 bps one-way), the highest of the workspace; the gross edge is about 18 to 24 bps per round trip (the two ways of reading it from the figures differ), so it survives a real half spread of 5 bps.
- Baselines: the same signal at random timing with the same exits beats 96% of 200 draws (median -1.70%, 5-95% range -6.90% to +5.89%). Holding with the same exposure: +0.63%.
- Deflated Sharpe 0.000 with 25 trials logged on BTCUSDT over this period (0.95 required). Criteria passed: net return, trade count, positive folds (at the minimum), break-even multiple, drawdown, random timing. Failed: Deflated Sharpe.
- GARCH: Gaussian MLE on 5,302 hourly returns before 2024-05-09 (omega 196.665707, alpha 0.189950, beta 0.766157, persistence 0.956), frozen in `features.py`; the recursion only filters forward from the unconditional variance. The fit used no validation window of any fold.
- Results exclude funding; the half spread of 1.0 bps and zero fees are assumptions (the user's broker charges spread only); take-profit fills assume a resting limit order filled on touch at no cost, which favors the result. Volume is real.

What was learned: a return that is a surprise for the regime-conditional volatility, with volume, continues; the same events measured in ATR multiples (`marubozu_*`, `breakout_*`) left less after costs. With 162 trades the sample is small and shocks cluster, so the 18 positive windows are not 18 independent confirmations. Not done: the PnL split by long and short, a flipped-direction control on the same triggers, sensitivity to the frozen GARCH parameters (each variation would be a new trial), and the cost sweep at a measured broker spread.

Independent reviews (agents `bias-reviewer` and `results-analyst`, run on this experiment; the sealed holdout was not read):
- Causality: no look-ahead, leakage or holdout use found. Prior extremes, volume baselines and rolling windows exclude the current bar or use trailing rows only; the trigger is read at the close and filled at the next open; the truncation test and the runner's causality check cover the barrier walk.
- Multiple testing: the engine counts 27 backtests on BTCUSDT over the same 900 validation days, and the real search is larger (entry-count grids, strategies designed before this one, the choice of constants inherited from earlier strategies on these windows). A trade-level t-statistic of about 1.6 to 1.7 (reviewer's approximation, lower once clustered trades are grouped) is what the best of about 27 noise strategies reaches. The Sharpe standard error is about 0.6, so a Sharpe near 0.9 over 2.5 years cannot reach a Deflated Sharpe of 0.95 at any trial count.
- Folds: 18 of 30 is exactly the 60% minimum (binomial p about 0.18); one flipped window fails the criterion. The "first 20 / last 10" split is a stability check on one pass over the same data, not out-of-sample.
- Random-timing control: the null is not centered at zero edge (median draws lose more than the cost drag), the percentile has a standard error of about 1.4 points with 200 draws, and the control does not isolate the direction from "trading after a high-volume event". A flipped-direction control on the same triggers would.
- Costs: costs are wired correctly, but a flat 1.0 bps half spread is applied at the open after a high-volume bar, exactly when spreads are widest; take-profit fills pay nothing; funding is excluded; the broker spread has not been measured.
- Minor: a same-direction trigger at bar t+12 is accepted and extends the position beyond 12 bars, and re-entry after an engine stop that the approximate barrier walk did not see is possible (a couple of trades); both are causal and small.

Verdict unchanged: **inconclusive**, not profitable. Most informative next test: the frozen rule on fresh data (new months or another liquid perpetual) with the trial count declared beforehand and a measured broker spread; cheaper gates: long/short split and flipped-direction control.
