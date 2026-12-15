---
status: inconclusive
signature: wide-range bar closing at its extreme (marubozu) + volume expansion; bar direction; barrier or time exit
style: day trading
timeframe: 1h
assets: [BTCUSDT]
volume: real
trials: 2  # ridge baseline, 1 backtest (the engine counts 20 logged backtests on BTCUSDT for the Deflated Sharpe)
---
# marubozu_volume_continuation_1h_3y

## Description
Re-test of `marubozu_volume_continuation_1h` with about three years of history (2023-10-01 to 2026-10-25, 30 validation windows of 30 days): the rules, parameters and `features.py` are byte-identical to the original; only the data range and the number of folds change. Thresholds of `evaluation.criteria` are the plugin defaults (0.95 Deflated Sharpe and random-timing percentile), fixed before running. About one third of the validation days (the last 10 windows, from 2025-12-31) were already used by the original experiment, so those results are reported separately from the 20 earlier windows, which no strategy of this workspace had seen.

Full-bodied candle continuation (Murphy, Japanese candlesticks: a candle whose close sits at its extreme shows one side in control for the whole period; volume is the confirmation that the candle is not a thin-book move). A bar whose range is at least 1.5 ATR, whose close is in the top (or bottom) 15% of the range and whose volume is 1.5x the previous day's mean is taken as the start of a move in the same direction.

Who is on the other side: those caught on the wrong side of a bar that closed at its extreme, who exit on the following bars. Why it can persist: stop-outs and chasing after a decisive bar. Why it fails: a decisive bar is often the last leg of a move.

## Features (the X axis)
1h bars, causal at the decision close; ATR is ATR(14) in 1h bars.

| Feature | Lookback (1h bars) | Why the progression, not the level |
|---|---|---|
| `range_atr` = (high - low) / ATR[t-1]; `close_position` = (close - low) / (high - low) | 1 + 14 | The bar's range against the volatility that preceded it, and where within it price settled: the intrabar path of the hour. |
| `volume_ratio_1_24` | 1 vs 24 | Participation behind the bar against the previous day. |
| `body_prev_1`, `body_prev_2` | 1, 2 | Signed bodies of the two previous bars: whether the marubozu continues a sequence or reverses it (diagnostic family, not a rule). |

## Rules
Long at the close of bar t (fill at the next open): `(high - low) >= 1.5 * ATR[t-1]`, `(close - low) / (high - low) >= 0.85` and `volume[t] >= 1.5 * mean(volume[t-24..t-1])`.
Short: same range and volume, with `(close - low) / (high - low) <= 0.15`.

Exit: ATR stop 2.0 and target 3.0 from the risk profile; the wanted side lasts at most 12 bars and goes flat as soon as the approximate barrier levels (from the trigger close and ATR) are touched; a new trigger inside the window is ignored, so there is no re-entry after a barrier exit.

Pre-registered parameters (not tuned on returns): range 1.5 ATR, close position 0.85, volume window 24 and ratio 1.5, hold 12.

Entry counts on the original 300 validation days (this re-test covers 900) (frequency only, no returns): 179 with these parameters; none were changed after counting.

## Data
BTCUSDT USD-M perpetual, Binance `aggTrades` (real volume with aggressor side), 2023-10-01 to 2026-12-10; sealed holdout [2026-10-26, 2026-12-11); walk-forward train 60D / validation 30D / 30 folds (900 validation days). Costs: fees 0, half spread 1.0 bps (assumption). Account 10,000 USD, 1% risk per trade, 25% concentration cap.

## Expected risks
- Exhaustion bars; clustering at scheduled events; the previous-ATR normalization lags volatility spikes; costs paid on every trade; funding excluded.

## Conclusions
Verdict: **inconclusive**. It passes 6 of 7 criteria and fails the Deflated Sharpe; the independent reviews conclude that the numbers do not demonstrate a tradable edge, mainly because of the cost assumption and a flat recent period.

- Signal diagnostic (ridge baseline, 30 folds, 12h forward return): mean rank IC +0.0394, HAC t 2.99, p 0.003, positive in 56% of days.
- Backtest (run 405e0596b09d), 30 validation windows of 30 days (2024-05-09 to 2026-10-25), 10,000 USD account: 602 trades, 0 skipped by lot. Net return +11.67% compounded (windows compound from a fresh 10,000 each, not one continuous equity path), 18 of 30 windows positive (exactly the 60% required); hit rate 47.5%, expectancy +1.92 USD, average win 32.61 / loss -25.85; annualized Sharpe 0.88; max drawdown 4.00% (worst inside a single window); average exposure 4.3%.
- Windows not seen by any earlier test (the first 20, before 2025-12-31): +11.93% (13 of 20 positive). The last 10, already used in the unchanged 10-month test: -0.22% (5 of 10). All of the gain comes from the first 20 windows.
- Costs: slippage 256.75 USD on a gross of +1415.38 USD; net at 0 bps +15.37%, 1 bps +11.67%, 2 bps +8.74%, 5 bps -0.04%, 10 bps -14.44%. Break-even 4.97 bps (5.0x the assumed 1 bps one-way); the gross edge is about 9 to 11 bps per round trip, the same size as twice the break-even.
- Baselines: the same signal at random timing with the same exits beats 99% of 200 draws (median -5.85%, 5-95% range -14.05% to +6.46%). Holding with the same exposure: +2.26%.
- Deflated Sharpe 0.000 with 20 trials logged on BTCUSDT over this period (0.95 required). Criteria passed: net return, trade count, positive folds (at the minimum), break-even multiple, drawdown, random timing.
- Results exclude funding; the half spread of 1.0 bps and zero fees are assumptions (the user's broker charges spread only); take-profit fills assume a resting limit order filled on touch at no cost, which favors the result.

Independent reviews (agents `bias-reviewer` and `results-analyst`, run on this experiment; the sealed holdout was not read):
- Causality: no look-ahead found. The approximate barrier logic in `signals`, the next-open fill, stop-first, ATR of the previous bar and the purge were checked and are sound; the truncation tests would catch a leak.
- Costs (the decisive point): the edge is about the size of the cost uncertainty. Break-even is 4.97 bps per fill, so a real half spread of 5 bps or more (or any exchange fee) leaves nothing. The spread of the broker's BTC contract has not been measured and has to be before taking this result seriously. Take-profit fills pay no cost and funding is not modeled.
- Regime: the gain is in 2024 to 2025; the last 10 windows are flat. Both noise and decay fit that, and 10 windows cannot tell them apart.
- Deflated Sharpe: the engine pools every logged backtest on the symbol (15m, 1h and 4h strategies, with a mean annualized Sharpe of -0.66), which inflates the penalty; but even with one trial the probabilistic Sharpe against zero is about 0.92. A Sharpe of 0.88 over about 2.5 years cannot reach 0.95 with any trial count. The 0.000 is not "the probability the edge is real is zero"; it says the sample is too short.
- Sample: standard error of the Sharpe about 0.6; 18 of 30 positive windows is not distinguishable from a coin (binomial p about 0.18). The 30 windows are slices of one fixed rule, not 30 independent confirmations.
- Random-timing control: it keeps the side mix, hold times and exits, but enters in calmer periods than the signal, so it does not isolate the signal from barrier mechanics after a volatility spike or from long-side drift. Not done yet: PnL split by long and short, and a flipped-direction control on the same triggers.
- Search: the engine counts 20 trials; the real search is larger (parameters chosen from entry counts, strategies designed and not run, the decision to re-test this one after a null result).

Missing before any stronger claim: the cost sweep at the broker's measured spread (plus funding or swap), the long/short split and flipped-direction control, and fresh data (the same frozen rule on another liquid perpetual, or forward months) with the trial count declared in advance. The holdout (46 days, about 30 trades) was not evaluated and has too little power to confirm anything.
