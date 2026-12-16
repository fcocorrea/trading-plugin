---
status: inconclusive
signature: long-only rolling volume-weighted average price trend (close above the 40-traded-bar VWAP with rising 6-bar VWAP slope) confirmed by 3-bar vs 24-bar activity-volume participation, latched until the close falls below the VWAP or the VWAP slope turns non-positive; ATR stop and take-profit from the risk profile
style: swing
timeframe: 4h
assets: [XAUUSDc]
volume: ticks
trials: 1
---
# Gold rolling VWAP trend, 4h long-only

## Description
The rolling volume-weighted average price (VWAP) is the average price at which the recent market
has actually transacted. On 4-hour traded bars, the strategy computes a 40-bar rolling VWAP of the
typical price, weighted by activity volume, and its 6-bar percent slope (one trading day). When a
close sits above the VWAP with the VWAP slope positive and the last 3 bars' activity volume at
least the 24-bar average, the long state latches on; it stays on until a close falls below the
VWAP or the VWAP slope turns non-positive. While the latch is on the harness holds the long
position and re-enters after a stop or take-profit; ATR stops and take-profit come from the risk
profile. Long-only because gold's secular demand and positive carry asymmetry make shorting its
rallies structurally inferior for a trend system.

## Timeframes
Entry timeframe (decision cadence): 4h; all indicators and the ATR of the risk profile are measured
on 4h bars. Single-timeframe strategy.

## Features (the X axis)
All windows end at the close of the decision bar and are computed on traded 4h bars only (positive
activity volume), never on the flat closed-session bars.

- `rolling_vwap.vwap_dist_40_4h`: `(close / VWAP40 - 1) * 100`, percent distance of the close from
  the 40-traded-bar rolling volume-weighted typical price. Progression: the price is located against
  the volume-weighted path of actual transactions (where the market's average participant is),
  replacing a static price level; positive means buyers are paying above the recent consensus.
- `rolling_vwap.vwap_slope_6_4h`: percent change of the VWAP40 over the last 6 traded 4h bars
  (about one trading day). Progression: the velocity of the volume-weighted consensus replaces its
  level; positive says the average transacted price is still rising.
- `volume_participation.vol_ratio_3_24_4h`: mean activity volume of the last 3 traded bars divided
  by the mean of the last 24. Progression: recent participation relative to its own norm replaces a
  single-bar volume threshold; at least 1.0 says the trend attempt is not a thin print.

## Rules
Pre-registered, fixed before any validation window was run:

- Entry trigger at a traded 4h close `t`: `vwap_dist_40_4h > 0` and `vwap_slope_6_4h > 0` and
  `vol_ratio_3_24_4h >= 1.0`.
- Exit trigger while long: `vwap_dist_40_4h < 0` or `vwap_slope_6_4h <= 0`.
- The long state is latched on traded bars: it turns on at an entry trigger when flat and turns off
  at an exit trigger; otherwise it keeps its previous value. Long only (no short side).
- The wanted side is +1 only on traded bars whose close timestamp (the execution time of the next
  bar's open) is inside the OTC CFD session (Sunday 22:00 UTC to Friday 21:00 UTC, daily break
  21:00-22:00 UTC); otherwise side is 0.
- The shared harness enters at the next bar's open and re-enters after a stop or take-profit while
  the state remains on; ATR(14) on 4h, stop 2.0 ATR, take-profit 4.0 ATR, break-even overlay,
  sizing, fees, slippage, kill switches and the account come from `setup.yaml` and
  `risk_profile.yaml`.

## Data
XAUUSDc (gold vs USD OTC CFD, Exness cent-account symbol; Dukascopy XAUUSD 1-minute bid candles as
free source), `generic_bars_csv` source, 4-hour time bars. Evaluation period [2022-09-01, 2026-09-01)
with 30 walk-forward folds of 180D train / 30D validation (validation 2024-03-15 .. 2026-08-31, 900
days); holdout [2026-09-01, 2026-12-15) sealed, never fetched or read. Volume is a tick/activity
proxy (`volume_ticks`), authorized by the user because OTC gold has no free real traded volume.

## Expected risks
- Range-bound or corrective markets make the close cross the VWAP repeatedly; the latch turns on
  and off and pays small stop-losses.
- The VWAP slope exit is slow at turning points and fast in noise, cutting a winner early or
  holding through a fade.
- Volume is Dukascopy's OTC feed activity (not real traded size); both the VWAP weights and the
  participation filter can be distorted by feed update rates.
- Results exclude daily CFD swaps/financing; the spread is an estimated 1.0 bps one-way cost.

## Conclusions   <!-- written when the run ends -->
Status: **inconclusive** (positive net return after costs, 246 trades, 5/7 criteria met; fails
Deflated Sharpe and random timing). A candidate only, not profitable.

Backtest run `73a1dc5b22ca`, 30 validation windows of `fwd_ret_24h` (2024-03-15 .. 2026-08-31, 900
days); model run `d73d7a5470d8` (3 features, latest run after a fixes pass). Volume is the
authorized tick/activity volume proxy (`volume_ticks`); the 1.0 bps one-way cost is an estimated
half-spread mix (maker 0.5 / taker 0.5 bps + 0.5 bps slippage); results exclude daily swaps/financing.

- Net return compounded **+10.86%** (annualized +4.27%); gross **+25.42 USD** before costs, fees
  1.07 + slippage 0.96 USD; 246 trades, hit rate 45.93%, expectancy +0.0951, average win 0.5740 /
  average loss -0.3119 (payoff 1.84), 2 skipped by minimum lot.
- Positive folds: **19/30** (63.3%, passes >=60%); Sharpe annualized **+1.38**; maximum drawdown
  1.10% (below the 15% ladder stop); average exposure 5.99%.
- Cost sweep (one-way bps: net): 0: +11.75%, 0.5: +11.25%, 1: +10.86%, 2: +9.37%, 5: +6.87%, 10:
  +2.08%, 20: -7.67%; break-even cost **12.30 bps (12.3x the assumed cost)**; random timing: beats
  **88%** of 200 draws (median +7.43%, 5-95% +2.47%..+11.97%); hold with the same exposure +4.84%.
- Deflated Sharpe **0.881** with **4** trials logged on XAUUSDc over this period. Checks: net
  positive ok, >=100 trades ok, positive folds ok, cost 2x ok, DSR NO, drawdown ok, random timing
  NO. Model layer: mean rank IC **0.0384**, HAC t 0.93, p 0.352, IC>0 in 53% of 129 weekly periods.
- What was learned: anchoring the trend state to a rising 40-bar rolling VWAP beat the Keltner and
  Ichimoku variants (+10.86% vs +5.99%/+7.64%), passed 5 of 7 criteria including 19/30 positive
  folds, but its timing still did not clear the 95th percentile of its own random-rotation baseline
  (88%) and DSR was 0.881 with 4 trials.
