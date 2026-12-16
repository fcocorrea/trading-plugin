---
status: inconclusive
signature: forming daily bar return since the UTC open in daily ATR at a fixed hour + close position inside the forming daily range + forming daily volume against its pro-rated baseline; continuation until the end of the UTC day; barrier or time exit
style: day trading
timeframe: 1h
assets: [ETHUSDT]
volume: real
trials: 2  # ridge baseline, 1 backtest (the engine counted 3 logged backtests on ETHUSDT; 28 earlier BTCUSDT strategies used the same 900 days)
---
# intraday_momentum_us_session_1h

## Description
Intraday time-series momentum. The return of the UTC day up to the start of the US session predicts the direction of
the rest of the day: documented for US equities (Gao, Han, Li and Zhou, 2018, the first half hour predicts the last)
and for the large cryptocurrencies (intraday momentum in BTC and ETH hourly returns). At the close of the 14:00 UTC bar,
when the forming daily candle has moved at least 0.5 daily ATR from the UTC open, sits near its extreme in the
direction of the move and carries at least the usual volume for that time of day, the trade follows the day's direction
until 24:00 UTC.

Who is on the other side: liquidity providers and short-horizon mean reverters during the US session. Why it can
persist: the US session concentrates flows that act on the information of the earlier hours with a delay (US
institutional desks, spot ETF creations and redemptions settled on US hours, delta hedging), so the morning's direction
is traded again in the afternoon. Why it fails: on days whose early move was liquidity-driven (Asian session
liquidations) the US session reverses it.

Different from the 28 BTC strategies: it is the first one that reads a higher timeframe (the forming 1d candle) and
the first that decides at a fixed hour on the day's path. `asia_range_london_breakout_1h` traded a range break during
London hours; this one trades the sign of the whole UTC-day move at the US open, without a range or a break.

## Timeframes
- Entry (decision cadence): 1h. The ATR of the risk profile (stops, target, size) is ETH ATR(14) on 1h.
- 1d forming bar (UTC day, 00:00 to 24:00): return so far, running high and low, volume so far. Read through
  `mtf.forming_bars`, so it uses only the 1h bars of the day up to the decision.
- 1d closed bars: ATR(14) and the mean of 20 daily volumes, read through `mtf.on_closed`.
- Decision only on the 1h bar that closes at 14:00 UTC (the 14th bar of the UTC day).

## Features (the X axis)
| Feature | Timeframe and lookback | Why the progression, not the level |
|---|---|---|
| `1d_ret_so_far_atr` = forming 1d close / 1d open - 1, over the closed 1d ATR(14) fraction | 1d forming; ATR 14 closed days | The size of the day's move so far in units of a normal day. |
| `1d_close_position_so_far` = (1d close - running low) / (running high - running low) | 1d forming | Whether the day is still at its extreme or already gave the move back. |
| `1d_volume_so_far_ratio_20` = forming 1d volume / (mean of 20 closed daily volumes x bars so far / 24) | 1d forming; 20 closed days | Participation in today's move against a normal day at the same point. |

## Rules
At the close of the 1h bar that closes at 14:00 UTC (fill at the 14:00 open of the next bar):
- Long if `1d_ret_so_far_atr >= 0.5`, `1d_close_position_so_far >= 0.7` and `1d_volume_so_far_ratio_20 >= 1.0`.
- Short if `1d_ret_so_far_atr <= -0.5`, `1d_close_position_so_far <= 0.3` and the same volume condition.

Exit: ATR stop 2.0 and target 3.0 from the risk profile; the wanted side lasts at most 10 bars (to the 24:00 UTC close)
and goes flat as soon as the approximate barrier levels are touched. At most one trade per day.

Pre-registered parameters (not tuned on returns): decision hour 14:00 UTC, day move 0.5 daily ATR, close position
0.7 / 0.3, daily ATR 14, volume baseline 20 days, ratio 1.0, hold 10. Entry counts on the 900 validation days
(frequency only), with these values and no other combination tried: 50 long and 61 short, 111 entries, barely above
the 100-trade minimum; any trade skipped by the lot size leaves it below.

## Data
ETHUSDT USD-M perpetual, Binance `aggTrades` stored as `bars_1m` (real volume), 2023-10-01 to 2026-12-10; sealed
holdout [2026-10-26, 2026-12-11); walk-forward train 60D / validation 30D / 30 folds. Costs: fees 0, half spread
1.0 bps (assumption). Account 10,000 USD, 1% risk, 25% concentration cap. No frozen fitted parameter. 24x7 market: no
closed hours inside the day.

## Expected risks
- The early move was a liquidation cascade and the US session reverses it.
- The US session open moves one hour with daylight saving time; a fixed 14:00 UTC decision is 30 minutes after the
  equity open in summer and 30 minutes before it in winter.
- Costs paid on every trade; funding excluded (a settlement falls at 16:00 UTC inside the holding period).

## Conclusions

Verdict: **inconclusive**. It passes 6 of 7 criteria and fails only the Deflated Sharpe (0.797 with 3 trials on ETHUSDT, 0.95 required). It is not called profitable, and the signal-layer criterion of `research.md` also fails.

- Signal diagnostic (ridge baseline on the 3 features over every hour, 10h forward return): mean rank IC -0.0207, HAC t -0.78, p 0.434, positive in 49% of days. The rule acts only at 14:00 UTC on about 12% of days, so this all-hours diagnostic does not test the conditional hypothesis; an IC restricted to the decision rows was not computed.
- Backtest (run 71a4594edb8c), 30 validation windows of 30 days (2024-05-09 to 2026-10-25), 10,000 USD account: 111 trades, 0 skipped by lot. Net +10.22% compounded (windows compound from a fresh 10,000 each), 18 of 30 windows positive (60%, exactly the minimum; one window at +0.04% and one at 0.00%); hit rate 48.6%, expectancy +8.94 USD, average win 56.05 / loss -35.70; annualized Sharpe 1.10; max drawdown 2.36% (worst inside a window); average exposure 0.88%. Projected to one year: +4.03%.
- Windows: first 20 +5.77%, last 10 +4.22%; both halves positive and the last 10 are stronger per window.
- Costs: slippage 48.85 USD on a gross of +1040.75 USD (about 42 bps per round trip). Net at 0 bps +10.62%, 1 bps +10.22%, 2 bps +9.74%, 5 bps +7.77%, 10 bps +5.31%, 20 bps -1.03%. Break-even 18.95 bps (19x), the widest cost margin of the workspace. The sweep does not charge take-profit exits (maker fee 0 scaled stays 0, and targets fill on touch), so the real margin is smaller.
- Baselines: random timing with the same exits, beats 99% of 200 draws (median +0.09%); holding the same net exposure -0.04%.
- Split of the same simulation (diagnostic, not a trial): longs 50 trades +525.95 USD, shorts 61 trades +465.95 USD; by exit, take-profit 26 (+2195.69), stop 27 (-1464.90), time exit 57 (+286.79); by year 2024 -209.28 (29 trades), 2025 +780.91 (35), 2026 +420.27 (47).
- Controls asked by the reviewers (diagnostics, not logged as trials): the same triggers with the direction flipped give -9.07% (114 trades), so the direction matters; random days at the same 14:00 decision hour, random side, same number of entries per window, 200 draws: median -0.79%, 5-95% -7.04% to +7.43%, the strategy beats 98%, so it is not a time-of-day effect.
- Results exclude funding (the 16:00 UTC settlement, and possibly 00:00, fall inside the hold); zero fees and a 1.0 bps half spread are assumptions (the user's broker charges spread only); take-profit fills on touch at no cost favor the result. Volume is real.

Independent reviews (agents `bias-reviewer` and `results-analyst`; the sealed holdout was not read):
- Causality: no look-ahead or leakage. The forming daily bar accumulates only the hours of the day up to the decision, the daily ATR and the 20-day volume baseline use complete days only, the 14th bar of the UTC day is the one stamped 14:00, and the fill is at the next open.
- Multiple testing: the engine counts 3 backtests on ETHUSDT, but the family of exits, volume confirmation and 1h cadence comes from 28 strategies on BTCUSDT over the same 900 days, which is highly correlated with ETH, and the idea was chosen after seeing them. With about 31 trials the best noise strategy reaches a trade-level t near 2.0 and a Sharpe near 1.6, the size of this result (t about 1.7 to 2.0, Sharpe 1.10 with a standard error of about 0.64). With an honest trial count the Deflated Sharpe would be close to zero.
- Folds: 18 of 30 is exactly the minimum (binomial p about 0.18); one window flipping fails it. Fold mean +0.33%, standard deviation 1.10%, t about 1.65.
- Costs and risk: costs are wired correctly but take-profit exits pay nothing; the 25% concentration cap leaves an effective risk of about 0.36% per trade, so +4% a year comes from very small positions.
- Minor: stop and target are anchored on the decision close in `signals` and on the fill in the simulator; 111 trades for 111 triggers shows the gap is rare.

What was learned: intraday momentum into the US session is the first rule of the workspace whose direction is confirmed by a flipped control and whose edge survives a time-of-day control, with a cost margin of about 19 bps. The evidence is still one pass over 900 days with 111 trades and a search that started from 28 strategies on a correlated asset. Most informative next test: the frozen rule on fresh data (BTCUSDT over the same days, or new months of ETHUSDT) with the trial count declared beforehand, and the IC restricted to the 14:00 decision rows.