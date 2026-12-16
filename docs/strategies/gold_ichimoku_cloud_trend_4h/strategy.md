---
status: inconclusive
signature: long-only Ichimoku cloud trend latch (close above the causal Senkou A/B cloud top, Tenkan-sen above Kijun-sen, 3-bar vs 24-bar activity-volume ratio at least 1.0), latched until the close falls below Kijun-sen; ATR stop and take-profit from the risk profile
style: swing
timeframe: 4h
assets: [XAUUSDc]
volume: ticks
trials: 1
---
# Gold Ichimoku cloud trend, 4h long-only

## Description
Ichimoku Kinko Hyo summarises trend, support and equilibrium with midpoints of recent high-low
ranges. On 4-hour traded gold bars the strategy uses the standard 9/26/52 settings: Tenkan-sen
(9-bar midpoint), Kijun-sen (26-bar midpoint) and the causal Senkou cloud plotted 26 bars ahead
(the current cloud is built from spans computed 26 bars earlier, never from future prices). When
the close is above the cloud top, Tenkan-sen is above Kijun-sen, and the last 3 bars' activity
volume is at least the 24-bar mean, the long state latches on; it stays on until a close falls
below Kijun-sen. ATR stops and take-profit come from the risk profile. Long-only.

## Timeframes
Entry timeframe (decision cadence): 4h; all indicators and the ATR of the risk profile are measured
on 4h bars. Single-timeframe strategy.

## Features (the X axis)
All windows end at the close of the decision bar and are computed on traded 4h bars only (positive
activity volume), never on the flat closed-session bars.

- `ichimoku_trend.tenkan_kijun_spread_4h`: `(Tenkan-sen - Kijun-sen) / close * 100`, the 9-bar
  midpoint minus the 26-bar midpoint in percent of close. Progression: the gap between the
  short-term and medium-term equilibrium replaces a static support level; positive means the
  recent balance point sits above the medium-term one.
- `ichimoku_trend.kumo_dist_4h`: `(close / cloud_top - 1) * 100`, percent distance above the
  current causal Ichimoku cloud top (`max(Senkou A, Senkou B)` built from spans computed 26 bars
  earlier). Progression: price relative to the causal equilibrium zone replaces a fixed price
  level; positive means price is trading above the zone.
- `ichimoku_trend.price_kijun_dist_4h`: `(close / Kijun-sen - 1) * 100`, percent distance from
  Kijun-sen; negative triggers the trend exit when the close falls below the medium-term midpoint.
- `volume_participation.vol_ratio_3_24_4h`: mean activity volume of the last 3 traded bars divided
  by the mean of the last 24. Progression: recent participation relative to its own norm replaces a
  single-bar volume threshold; at least 1.0 says the move is not a thin print.

## Rules
Pre-registered, fixed before any validation window was run:

- Entry trigger at a traded 4h close `t`: `tenkan_kijun_spread_4h > 0` and `kumo_dist_4h > 0` and
  `vol_ratio_3_24_4h >= 1.0`.
- Exit trigger while long: `price_kijun_dist_4h < 0` (close below Kijun-sen).
- The long state is latched on traded bars: it turns on at an entry trigger when flat and off at
  an exit trigger; otherwise it keeps its previous value. Long only (no short side).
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
- In range-bound or corrective markets the cloud flips and the close crosses Kijun-sen repeatedly,
  latching on and off and paying small losses.
- The 26-bar Kijun exit can be whipsawed by normal noise in a strong trend, cutting a winner early
  and re-entering higher.
- Volume is Dukascopy's OTC feed activity (not real traded size); the participation filter can be
  distorted by feed update rates.
- Results exclude daily CFD swaps/financing; the spread is an estimated 1.0 bps one-way cost.

## Conclusions   <!-- written when the run ends -->
Status: **inconclusive** (positive net return after costs, 237 trades, 4/7 criteria met; fails
positive fold share, Deflated Sharpe and random timing). Candidate only, not profitable.

Backtest run `670f4aacdec9`, 30 validation windows of `fwd_ret_24h` (2024-03-15 .. 2026-08-31, 900
days); model run `8e95ab8c84fa` (4 features). Volume is the authorized tick/activity volume proxy
(`volume_ticks`); the 1.0 bps one-way cost is an estimated half-spread mix (maker 0.5 / taker 0.5
bps + 0.5 bps slippage); daily swaps/financing are excluded.

- Net return compounded **+7.64%** (annualized +3.03%); gross **+18.71 USD** before costs, fees
  1.04 + slippage 0.95 USD; 237 trades, hit rate 47.68%, expectancy +0.0706, average win 0.5221 /
  average loss -0.3409, 3 skipped by minimum lot.
- Positive folds: **16/30** (53.3%, below 60%); Sharpe annualized **+1.09**; maximum drawdown 1.22%;
  average exposure 5.38%.
- Cost sweep (one-way bps: net): 0: +8.40%, 1: +7.64%, 2: +6.58%, 5: +3.92%, 10: +0.17%, 20:
  -9.14%; break-even cost **10.10 bps (10.1x)**; random timing: beats **52%** of 200 draws (median
  +7.56%, 5-95% +2.17%..+12.43%); hold with the same exposure +4.33%.
- Deflated Sharpe **0.659** with **6** trials logged on XAUUSDc over this period. Checks: net
  positive ok, >=100 trades ok, positive folds NO, cost 2x ok, DSR NO, drawdown ok, random timing
  NO. Model layer: mean rank IC **0.0692**, HAC t 1.93, p 0.055, IC>0 in 56% of 129 weekly periods.
- What was learned: the Ichimoku cloud latch produced positive gross and strong break-even, but its
  timing was indistinguishable from random shifts of its own signal (52nd percentile) and fold
  consistency stayed below the 60% threshold; the positive near-significant ridge IC did not
  translate into random-timing timing alpha.
