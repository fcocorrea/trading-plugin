---
status: inconclusive
signature: pierce of the 48-bar extreme that closes back inside the range + close in the rejecting half of the bar + volume expansion; counter to the pierce; barrier or time exit
style: day trading
timeframe: 1h
assets: [BTCUSDT]
volume: real
trials: 2  # ridge baseline, 1 backtest (the engine counted 23 logged backtests on BTCUSDT for the Deflated Sharpe)
---
# failed_breakout_spring_upthrust_1h

## Description
Failed breakout (Wyckoff spring and upthrust; Murphy, false breakouts in trading ranges). Price takes out the low (or
high) of the previous 48 hours, triggers the stops resting there, and closes back inside the range in the same hour
on heavy volume. The break was rejected: passive liquidity absorbed the stops and nobody followed. The trade is the
reversal, long after a spring and short after an upthrust.

This is not the earlier counter-trend strategies: it does not fade a move because it is stretched (VWAP, climax, flush),
it fades only a break that has already failed, within the bar, which is an observable rejection of a level.

Who is on the other side: the traders who entered on the breakout and the stops that were just run. Why it can persist:
stops cluster beyond obvious extremes, and the liquidity that absorbs them is paid for providing it. Why it fails:
the first bar of a real breakout can also close back inside, and counter-trend trades lose in strong trends.

## Features (the X axis)
1h bars stamped with their close time; ATR is ATR(14) in 1h bars of the previous bar.

| Feature | Lookback (1h bars) | Why the progression, not the level |
|---|---|---|
| `pierce_below_48_atr`, `pierce_above_48_atr` = distance beyond the extreme of the 48 previous bars / ATR[t-1] | 48 | How deep the break went, not only that a level was crossed. |
| `close_over_prior_low_atr`, `close_under_prior_high_atr` | 48 | How far back inside the bar closed: the size of the rejection. |
| `close_position` = (close - low) / (high - low) | 1 | Where inside the bar price settled. |
| `volume_ratio_1_24` | 1 vs 24 | Participation behind the rejection against the previous day. |

## Rules
At the close of bar t (fill at the next open):
- Long (spring) if `low[t] < min(low[t-48..t-1])`, `close[t] > min(low[t-48..t-1])`, `close_position >= 0.5` and `volume_ratio_1_24 >= 1.5`.
- Short (upthrust) if `high[t] > max(high[t-48..t-1])`, `close[t] < max(high[t-48..t-1])`, `close_position <= 0.5` and the same volume condition.

Exit: ATR stop 2.0 and target 3.0 from the risk profile; the wanted side lasts at most 12 bars and goes flat as soon as the
approximate barrier levels are touched; a new trigger inside the window is ignored.

Pre-registered parameters (not tuned on returns): extreme window 48, close position 0.5, volume window 24, ratio 1.5, hold 12.
Entry counts on the 900 validation days (frequency only, no returns): windows 24 and 48 with ratios 1.0, 1.5 and 2.0 gave
between 169 and 534 events per side; window 48 and ratio 1.5 (294 springs, 269 upthrusts) was fixed.

## Data
BTCUSDT USD-M perpetual, Binance `aggTrades` (real volume), 2023-10-01 to 2026-12-10; sealed holdout [2026-10-26, 2026-12-11);
walk-forward train 60D / validation 30D / 30 folds (900 validation days). Costs: fees 0, half spread 1.0 bps (assumption).
Account 10,000 USD, 1% risk per trade, 25% concentration cap.

## Expected risks
- The first bar of a real breakout also closes back inside; counter-trend entries in strong trends; the extreme window is
  arbitrary; costs paid on every trade; funding excluded.

## Conclusions

Verdict: **inconclusive**. It passes 6 of 7 criteria and fails only the Deflated Sharpe, which with a Sharpe of 0.88 over about 2.5 years cannot reach 0.95 whatever the trial count (the same wall as `marubozu_volume_continuation_1h_3y`). It is not called profitable.

- Signal diagnostic (ridge baseline, 30 folds, 12h forward return, computed on every hour): mean rank IC +0.0093, HAC t 0.46, p 0.644, positive in 50% of days. The diagnostic is a poor test of a rare event rule (about 2.6% of the bars trigger) and is reported as is.
- Backtest (run e9cc4da9b2f2), 30 validation windows of 30 days (2024-05-09 to 2026-10-25), 10,000 USD account: 432 trades, 0 skipped by lot. Net return +9.94% compounded (windows compound from a fresh 10,000 each, not one continuous equity path), 18 of 30 windows positive (60%, exactly the minimum); hit rate 52.1%, expectancy +2.25 USD, average win 29.63 / loss -27.50; annualized Sharpe 0.88; max drawdown 2.59% (worst inside a single window); average exposure 3.69%. Projected to one year: +3.92%.
- Windows: the first 20 (2024-05-09 to 2025-12-29): +7.78%; the last 10, already seen by earlier strategies of the workspace: +2.00%. Both halves are positive, unlike `marubozu_volume_continuation_1h_3y`, whose last 10 windows were flat.
- Costs: slippage 194.60 USD on a gross of +1168.30 USD. Net at 0 bps +12.34%, 1 bps +9.94%, 2 bps +6.82%, 5 bps +0.97%, 10 bps -9.66%. Break-even 5.46 bps (5.5x the assumed 1 bps one-way); the gross edge is about 11 bps per round trip, so a real half spread of 5 bps or more leaves nothing.
- Baselines: the same signal at random timing with the same exits beats 98% of 200 draws (median -5.54%, 5-95% range -15.45% to +3.77%). Holding with the same exposure: +1.92%.
- Deflated Sharpe 0.000 with 23 trials logged on BTCUSDT over this period (0.95 required). Criteria passed: net return, trade count, positive folds (at the minimum), break-even multiple, drawdown, random timing. Failed: Deflated Sharpe.
- Results exclude funding; the half spread of 1.0 bps and zero fees are assumptions (the user's broker charges spread only); take-profit fills assume a resting limit order filled on touch at no cost, which favors the result. Volume is real.

What was learned: the only counter-trend rule of this workspace with a positive gross edge is the one that fades a break that has already failed inside the bar, not one that fades a stretched move. The edge is the size of the cost uncertainty, like `marubozu_volume_continuation_1h_3y`. Not done: the PnL split by long (spring) and short (upthrust), a flipped-direction control on the same triggers, and the cost sweep at a measured broker spread.

Independent reviews (agents `bias-reviewer` and `results-analyst`, run on this experiment; the sealed holdout was not read):
- Causality: no look-ahead, leakage or holdout use found. Prior extremes, volume baselines and rolling windows exclude the current bar or use trailing rows only; the trigger is read at the close and filled at the next open; the truncation test and the runner's causality check cover the barrier walk.
- Multiple testing: the engine counts 27 backtests on BTCUSDT over the same 900 validation days, and the real search is larger (entry-count grids, strategies designed before this one, the choice of constants inherited from earlier strategies on these windows). A trade-level t-statistic of about 1.6 to 1.7 (reviewer's approximation, lower once clustered trades are grouped) is what the best of about 27 noise strategies reaches. The Sharpe standard error is about 0.6, so a Sharpe near 0.9 over 2.5 years cannot reach a Deflated Sharpe of 0.95 at any trial count.
- Folds: 18 of 30 is exactly the 60% minimum (binomial p about 0.18); one flipped window fails the criterion. The "first 20 / last 10" split is a stability check on one pass over the same data, not out-of-sample.
- Random-timing control: the null is not centered at zero edge (median draws lose more than the cost drag), the percentile has a standard error of about 1.4 points with 200 draws, and the control does not isolate the direction from "trading after a high-volume event". A flipped-direction control on the same triggers would.
- Costs: costs are wired correctly, but a flat 1.0 bps half spread is applied at the open after a high-volume bar, exactly when spreads are widest; take-profit fills pay nothing; funding is excluded; the broker spread has not been measured.
- Minor: a same-direction trigger at bar t+12 is accepted and extends the position beyond 12 bars, and re-entry after an engine stop that the approximate barrier walk did not see is possible (a couple of trades); both are causal and small.

Verdict unchanged: **inconclusive**, not profitable. Most informative next test: the frozen rule on fresh data (new months or another liquid perpetual) with the trial count declared beforehand and a measured broker spread; cheaper gates: long/short split and flipped-direction control.
