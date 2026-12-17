---
status: inconclusive
signature: break of the last confirmed 15m swing high (low) on the cash series + three-bar fair value gap left by a displacement bar with tick volume above its 20-bar mean + first retrace into the gap that closes without filling it; break direction; structural stop beyond the bar that launched the displacement, target 2R; flat at 15:45 New York
style: day trading
timeframe: 15m
assets: [USTECc]
volume: ticks
trials: 2  # ridge baseline, 1 backtest; 10 backtests on USTECc over the same windows when it ran
---
# bos_fvg_retrace_15m

## Description
Smart Money break of structure with a fair value gap. A displacement bar that breaks the last swing high and leaves a three-bar gap (the third bar's low above the first bar's high) shows one-sided aggressive buying; the gap is an inefficiency that price tends to revisit, and the first retrace into it gives a trend-continuation entry close to the origin of the move. Who is on the other side: the counter-trend traders selling the retrace.

## Timeframes
Single timeframe: 15m. Swings are read on the series of 15m cash bars across sessions; gaps only inside one session. ATR(14) of the risk profile is measured on 15m bars.

## Features (the X axis)
| Feature | Timeframe and lookback | Why the progression, not the level |
|---|---|---|
| `15m_fvg_distance_atr` | 15m cash bars, up to 12 bars after the gap | How far the close has retraced toward the gap, signed by the break direction: the trajectory of the pullback, not the price level. |
| `15m_fvg_gap_atr` | 3 cash bars | Size of the displacement's imbalance in ATR, signed by direction. |
| `15m_volume_ratio_20` | 15m cash bars, 21 bars | Participation behind the displacement. |

## Rules
Structure: a BOS up is the first 15m cash close above the last confirmed swing high (5-bar fractal of the cash series across sessions); each swing is broken once.

Setup: at the close of cash bar i, bars i-2, i-1, i of one session with low[i] > high[i-2] (bullish gap), a BOS up on bar i-1 or i, and tick volume of bar i-1 above the mean of the previous 20 cash bars. It stays active 12 cash bars of the same session, until a newer setup replaces it, a close below high[i-2] cancels it, or it triggers once.

Entry: long at the close of the first later cash bar (opening 09:45 to 14:30) that trades down into the gap (low <= low[i]) and closes at or above high[i-2]. At most one entry a day. Short mirrors it.

Invalidation: low[i-2], the low of the bar that launched the displacement: trading below it erases the whole imbalance and the move that broke structure.

The engine places the stop 0.25 ATR beyond the invalidation, the target at 2R and moves the stop to the cost-covering
level at 1R. Stop distance from the decision close in ATR(14) of 15m (level + 0.25 ATR buffer), over the 109 entries before the first validation window (frequency only): p5 1.10, p25 1.51, median 1.88, p75 2.54, p95 3.42.

Exit: the stop, the 2R target or break-even; otherwise flat from the decision at 15:45 New York (no overnight, no swap).
`signals` emulates the barriers (R measured from the next open, break-even at the cost-covering level) so that the
engine does not re-enter.

Pre-registered parameters (SMC conventions, not tuned on returns): 5-bar fractal swings, gap of three consecutive cash bars, displacement volume above the mean of 20 cash bars, retrace within 12 bars, decisions 10:00 to 14:45, one entry a day, flat 15:45, ATR 14, buffer 0.25 ATR, target 2R, break-even at 1R. Entry counts before the holdout (frequency only): 393 (150 long, 243 short), 109 before the first validation window, so about 284 fall in the validation windows.

## Data
USTECc (Nasdaq 100 CFD, Exness cent account, MT5 `Exness-MT5Real22`), one-minute bars exported from MT5, 2019-07-16 to
2026-12-15, `volume_ticks`. Session: regular US cash session 09:30-16:00 New York, NYSE holidays and early closes
excluded. Walk-forward 60 validation windows of 30D (train 60D) stepped back from the holdout start (2021-07-12 to
2026-06-16); sealed holdout [2026-06-16, 2026-12-16). Costs: fees 0, half spread 0.5 bps (assumption; the MT5 spread
since 2026-09-29 is about 0.2 bps half). No parameter is fitted.

## Expected risks
- The retrace can be the start of a full reversal (the gap fills and price keeps going).
- Tick volume is a broker feed proxy for participation, and it follows the time of day (the opening hour is always heavier); the spread is an assumption (0.5 bps half spread, fees 0).
- The 25% concentration cap binds on the Nasdaq CFD, so the effective risk per trade is far below 1%: returns are small in absolute terms.
- SMC labels (sweep, order block, fair value gap) are discretionary concepts; the causal definitions here are one reading of them, and each alternative definition would be a different trial.

## Conclusions
Run 2026-12-17 (`/trading:discover USTECc` Smart Money Concepts, strategy 68), structural stop of the risk profile
(invalidation + 0.25 ATR, target 2R, break-even at 1R), 60 validation windows of 30 days (2021-07-12 to 2026-06-16); the
sealed holdout was not read. Tick volume, half spread 0.5 bps assumed (fees 0), swap excluded (no overnight position).

- Signal: ridge baseline failed to train (run ee8949ae0a40: fold 21: 39 training rows and 33 validation rows; need at least 50 and 1. Check data coverage.); the features exist only while a setup is active, so some folds have fewer than the 50 training rows the engine needs; no IC.
- Backtest (run 26ebac6b531b): 284 trades, net +3.36% folds compounded (+0.67% a year,
  extrapolated), hit rate 51.1% (average win 12.0 USC, average loss -11.3 USC), Sharpe
  0.49, max drawdown 0.71%. 32 of 60 windows positive; first 30 windows +1.92%,
  last 30 +1.38%; the 5 best windows compound to +3.80%.
- Costs: gross +402.2 USC, slippage 68.3 USC. Break-even cost 2.78 bps one way
  (5.6x the assumed 0.5 bps). Cost sweep: 0: +4.02% | 0.25: +3.69% | 0.5: +3.36% | 1: +2.59% | 2: +1.18% | 5: -3.30% | 10: -10.04% | 20: -21.85%.
- Random timing with the same exits: beats 99% of 200 draws (median -0.55%). Holding the same net
  exposure: -0.06%.
- Deflated Sharpe 0.431 with 10 backtests logged on USTECc over these windows when it ran.
- Criteria: passes net_return_positive, min_trades, survives_cost_multiple, drawdown_within_ladder, beats_random_timing; fails positive_folds, deflated_sharpe. Verdict: inconclusive, not profitable (fails positive_folds and deflated_sharpe).

What was learned: a break of structure with a heavy-volume fair value gap and its first retrace times entries better than random draws with the same exits and survives costs with a wide margin, but the edge is small (+0.67% a year at the 25% concentration cap), positive in only 53% of the windows and concentrated (the 5 best windows add more than the total); with 10 backtests on the same windows its Sharpe is not distinguishable from luck. Trials: 2 (one ridge configuration, one backtest).

### Review (bias-reviewer and results-analyst, 2026-12-17)
- No look-ahead, no leakage, holdout sealed (loader stops before 2026-06-16); no parameter is fitted. Pivots are used
  from their confirmation bar, the BOS and setup loops read rows <= t, the three gap bars belong to one session, the
  volume mean is shifted, and the barrier emulation reads the next open only on rows t + 1 onward.
- Statistics: fold mean +0.055% with a standard deviation of 0.324% (t about 1.3, p about 0.19); Sharpe 0.49 over about
  4.9 years (t about 1.1). The best of 10 noise strategies reaches t about 1.5 and the best of 16 about 1.8. The 5 best
  windows add +3.80%; the other 55 lose about 0.4%. 53% positive windows against the pre-registered 60%.
- Trials: the DSR used the 10 backtests logged when it ran; 16 backtests (59-74), 16 ridge runs and a search over SMC
  definitions share the same 60 windows. With N >= 16 on one frequency the DSR would be lower than 0.431.
- Random timing: the engine rotates the whole `side` vector, held rows included; on the rotated path the engine exits on
  a barrier while the side is still held and re-enters at the next open, so the draws trade more and pay more costs than
  the rule, and they also fall overnight. The 99th percentile is inflated; even at face value about 15% of 16 noise
  strategies would reach it.
- Emulation versus engine: R is measured from the raw open and the cost-covering level is fixed at 2 x 0.5 bps, while the
  engine uses the fill and scales break-even with the cost of each sweep step. At 0.5 bps the run is clean (284 trades =
  393 entries - 109 before validation), but the cost sweep and the 2.78 bps break-even are computed on slightly different
  trade sets (probably conservative). No test compares the emulation with the simulator.
- Execution: targets fill on a touch without slippage; if the MT5 bars are bid prices (not confirmed), short targets
  (62% of entries) trigger without the spread. The 0.5 bps assumption leans on the MT5 spread since 2026-09-29, inside the
  holdout period (cost information, not returns); the 2021-2026 spread was never measured.
- Cosmetic: the `base_view` docstring says cash bars open up to 15:55; on 15m the code uses 15:45 (correct).
- Verdict of both: the code measures what it claims, but the result is not distinguishable from luck after the USTECc
  search. Do not open the holdout or move it to the live cent account on this result. Status stays inconclusive.
