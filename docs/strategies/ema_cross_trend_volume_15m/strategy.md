---
status: inconclusive
signature: 9-bar EMA crossing the 21-bar EMA of the 15m cash closes in the direction of the 80-bar EMA's slope + cross bar tick volume above the mean of the previous 20 cash bars; cross direction; structural stop beyond the extreme of the session's last five cash bars, target 2R; flat at 15:45 New York
style: day trading
timeframe: 15m
assets: [USTECc]
volume: ticks
trials: 2  # ridge baseline, 1 backtest; 8 backtests on USTECc over the same windows in this run
---
# ema_cross_trend_volume_15m

## Description
Murphy's moving-average crossover with a trend filter and volume confirmation on the Nasdaq 100 CFD. The short EMA
crossing the medium EMA in the direction of the three-session trend marks the end of a counter-trend swing; a cross bar
with rising participation says the trend's buyers (sellers) are back. Who is on the other side: the counter-trend traders
of the swing that just ended.

## Timeframes
Entry (decision cadence): 15m. The EMAs run on the cash bars of regular sessions (09:30 to 15:45 New York), across
sessions, leaving out the overnight book and closed hours; the 80-bar EMA (about three sessions) is the macro view on the
same timeframe. The ATR of the risk profile (the 0.25 ATR stop buffer and the break-even cushion) is ATR(14) on 15m bars.

## Features (the X axis)
| Feature | Timeframe and lookback | Why the progression, not the level |
|---|---|---|
| `15m_ema_9_21_spread_atr`, `15m_ema_9_21_spread_change_atr` | 15m cash bars, 21 bars | The short-term momentum and its one-bar change: the cross is the sign change of a trajectory, not price above a line. |
| `15m_ema_80_slope_4_atr` = change of the 80-bar EMA over 4 bars / ATR | 15m cash bars, 84 bars | The direction of the three-session trend the cross must agree with. |
| `15m_volume_ratio_20` = tick volume / mean of the previous 20 cash bars | 15m cash bars, 21 bars | Participation behind the cross. |

## Rules
At the close of a cash bar that opens 09:45 to 14:30 New York (decision 10:00 to 14:45, fill at the next open), at most one
entry a day:
- Long when the 9-bar EMA crosses above the 21-bar EMA (spread positive now, not positive on the previous cash bar), the
  80-bar EMA rose over the last 4 cash bars, and the bar's tick volume is above the mean of the previous 20 cash bars.
- Short on the mirror conditions.

Invalidation: the extreme of the swing the cross came from, the lowest low of the session's last 5 cash bars for a long
(highest high for a short), never reaching across the night: below it the swing was not over. The engine places the stop
0.25 ATR beyond it, the target at 2R and moves the stop to the cost-covering level at 1R. Stop distance from the decision
close in ATR(14) of 15m, over the 60 entries before the first validation window (frequency only): p5 1.24, p25 2.50,
median 3.19, p75 3.88, p95 5.44.

Exit: the stop, the 2R target or break-even; otherwise flat from the decision at 15:45 New York (no overnight, no swap).
`signals` emulates the barriers so that the engine does not re-enter.

Pre-registered parameters (conventional, not tuned on returns): EMAs 9, 21 and 80, slope over 4 bars, volume above the
mean of 20 bars, swing of 5 bars within the session (bounded to the session before any run, because across the night the
window reached past the gap), decisions 10:00 to 14:45, flat 15:45, ATR 14, buffer 0.25 ATR, target 2R, break-even at 1R.
Entry counts before the holdout: 235 (about 34 a year; 100 long, 135 short), 60 before the first validation window, so
about 175 fall in the validation windows.

## Data
USTECc (Nasdaq 100 CFD, Exness cent account, MT5 `Exness-MT5Real22`), one-minute bars exported from MT5, 2019-07-16 to
2026-12-15, `volume_ticks`. Walk-forward 60 validation windows of 30D (train 60D) stepped back from the holdout start;
sealed holdout [2026-06-16, 2026-12-16). Costs: fees 0, half spread 0.5 bps (assumption). No parameter is fitted.

## Expected risks
- Crosses lag and whipsaw in ranges.
- Early in the session the swing window has fewer than 5 bars and the stop is tight.
- The volume filter compares against the previous 20 cash bars, so it passes more easily in the morning than at lunch.
- Tick volume is a broker feed proxy; the spread is an assumption.

## Conclusions
Run 2026-12-17 (`/trading:discover USTEC`, strategy 65), structural stop of the risk profile (extreme of the session's last
5 cash bars + 0.25 ATR, target 2R, break-even at 1R), 60 validation windows of 30 days (2021-07-12 to 2026-06-16); the
sealed holdout was not read. Tick volume, half spread 0.5 bps assumed (fees 0), swap excluded (no overnight position).

- Signal: ridge baseline mean rank IC -0.001 against the 1h forward return (HAC t -0.06, p 0.96, positive in 49% of
  folds): the features carry no signal across all cash hours; the rule trades about one bar in 120.
- Backtest (run 1716c02511ff): 175 trades, net +2.91% folds compounded (+0.58% a year, extrapolated), hit rate 51.4%
  (average win 16.2 USC, average loss -15.0 USC: the 2R target is rarely reached before 15:45, so most trades end on time
  or at break-even), Sharpe 0.45, max drawdown 0.81%. 26 of 60 windows positive (43%, below 60%).
- Gains are concentrated: the 5 best windows add +3.64%, more than the total; both halves are positive (first 30 windows
  +1.83%, last 30 +1.06%).
- Break-even cost 3.66 bps one way (7.3x the assumed 0.5 bps). Cost sweep: +3.42% at 0 bps, +1.55% at 2 bps, -0.96% at
  5 bps. Slippage took 42 of 332 USC of gross PnL (13%).
- Random timing with the same exits: beats 99% of 200 draws (median -0.30%). Holding the same net exposure: -0.04%.
- Deflated Sharpe 0.510 with 8 backtests logged on USTECc over this period (7 when it ran).
- Criteria: passes net return, trades, cost multiple, drawdown and random timing (5 of 7); fails positive folds and the
  Deflated Sharpe. Verdict: inconclusive, not profitable.

What was learned: on the Nasdaq CFD, a trend-aligned EMA cross on rising participation times entries better than random
draws with the same structural exits and survives costs with a wide margin, but the edge is small (+0.58% a year at the
25% concentration cap), lives in a few windows, and with 8 trials on the same days its Sharpe is not distinguishable from
luck. Trials: 2 (one ridge configuration, one backtest).

### Review (bias-reviewer and results-analyst, 2026-12-17)
- No look-ahead, no leakage, holdout sealed (loader stops before 2026-06-16). The measurement is sound for what the code
  does, with one caveat: the barrier emulation in `signals` moves its break-even stop to 0.1 ATR beyond `close[t]`,
  while the engine's is the cost-covering level from the fill (`offset_atr: 0`), and it measures R from `close[t]`
  instead of the next open. After 1R, a pullback to within 0.1 ATR of the entry makes `signals` go flat and the engine
  exits on the signal, before its own break-even stop. The direction of the effect is unknown; exit reasons are not
  stored. The same emulation is in all eight strategies of the run.
- Statistics: fold mean +0.048% with a standard deviation of about 0.31% (t about 1.2); the three best windows (2022-02,
  2022-08, 2025-03/04, selloffs) add +2.49% of the +2.91%; without the four best windows the result is negative. Short
  heavy (135 of 235 entries).
- The Deflated Sharpe mixes per-bar Sharpes of 5m and 15m trials without converting them; on one basis it is about 0.48
  with 7 trials, lower with the 8 now logged.
- The random-timing baseline rotates the signal over every bar of the window, overnight and closed hours included, while
  the rule only trades 10:00-14:45 and is flat by 15:45. Against the strategy's own fold spread, +2.91% is about the 91st
  percentile, not the 99th; and it is the best of 8.
- The pre-registered signal test (ridge IC with a HAC interval excluding zero) failed: IC -0.001.
- Verdict of both: not distinguishable from luck; do not open the holdout on this result. Status stays inconclusive.
