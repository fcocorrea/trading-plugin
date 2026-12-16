---
status: inconclusive
signature: long-only Keltner channel breakout (close above EMA10 plus 1.2 ATR10) confirmed by 3-bar vs 24-bar activity-volume participation, latched until close falls below the EMA10 middle line; ATR stop and take-profit from the risk profile
style: swing
timeframe: 4h
assets: [XAUUSDc]
volume: ticks
trials: 1
---
# Gold Keltner channel breakout trend, 4h long-only

## Description
Gold's persistent bull phases are built from bursts where price breaks away from its recent average
range on expanding participation. On 4-hour traded bars, the strategy computes a Keltner channel:
the 10-bar EMA middle line plus/minus 1.2 times the 10-bar average true range. When the close is
above the upper band and the last 3 bars' activity volume is at least the 24-bar average, the
strategy latches a long state; it keeps the long state until a close falls below the EMA10 middle
line, which is the classic Keltner trend exit. While the latch is on, the shared harness holds the
long position and re-enters after a stop or take-profit; ATR stops and take-profit come from the
risk profile. The strategy is long-only because gold's secular demand and positive carry
asymmetry make shorting rallies a structurally inferior side for a breakout system.

## Timeframes
Entry timeframe (decision cadence): 4h; all indicators and the ATR of the risk profile are measured
on 4h bars. Single-timeframe strategy.

## Features (the X axis)
All windows end at the close of the decision bar and are computed on traded 4h bars only (positive
activity volume), never on the flat closed-session bars.

- `keltner_breakout.keltner_upper_dist_4h`: `(close - (EMA10 + 1.2 * ATR10)) / ATR10` on traded 4h
  bars; positive values mean the close has broken above the Keltner upper band by that many ATR.
  Progression: band distance scaled by current volatility replaces a static price level; a break of
  0.2 ATR means something different in a quiet than in a violent market.
- `keltner_breakout.ema_dist_10_4h`: `close / EMA10 - 1`, distance from the Keltner middle line in
  percent. It is negative when the close falls below the middle line and triggers the trend exit.
- `volume_participation.vol_ratio_3_24_4h`: mean activity volume of the last 3 traded bars divided
  by the mean of the last 24. Progression: recent participation relative to its own norm replaces a
  single-bar volume threshold; at least 1.0 says the breakout is not a thin print.

## Rules
Pre-registered, fixed before any validation window was run:

- Entry trigger at a traded 4h close `t`: `keltner_upper_dist_4h > 0` and
  `vol_ratio_3_24_4h >= 1.0`.
- Exit trigger while long: `ema_dist_10_4h < 0` (close below the EMA10 middle line).
- The long state is latched on traded bars: it turns on at an entry trigger when flat, and turns off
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
- False breakouts in range-bound or corrective markets: the close slips back below EMA10 and the
  long exits with a small loss, and repeated triggers erode the account.
- The EMA10 middle exit can be whipsawed by normal noise in a strong trend, cutting a winner early
  and re-entering higher.
- Volume is Dukascopy's OTC feed activity (not real traded size); the participation filter can be
  distorted by feed update rates.
- Results exclude daily CFD swaps/financing; the spread is an estimated 1.0 bps one-way cost.

## Conclusions   <!-- written when the run ends -->
Status: **inconclusive** (positive net return after costs, 163 trades, 4/7 criteria met; fails
positive fold share, Deflated Sharpe and random timing). A candidate only, not profitable.

Backtest run `e2a014035389`, 30 validation windows of `fwd_ret_24h` (2024-03-15 .. 2026-08-31, 900
days); model run `b6746bb95c87` (3 features, latest run after a fixes pass). Volume is the
authorized tick/activity volume proxy (`volume_ticks`); the 1.0 bps one-way cost is an estimated
half-spread mix (maker 0.5 / taker 0.5 bps + 0.5 bps slippage); results exclude daily swaps/financing.

- Net return compounded **+5.99%** (annualized +2.39%); gross **+14.54 USD** before costs, fees
  0.71 + slippage 0.65 USD; 163 trades, hit rate 44.17%, expectancy +0.0808, average win 0.4917 /
  average loss -0.2442 (payoff 2.01), 0 skipped by minimum lot.
- Positive folds: **17/30** (56.7%, below 60%); Sharpe annualized **+1.12**; maximum drawdown 0.88%
  (below the 15% ladder stop); average exposure 3.40%.
- Cost sweep (one-way bps: net): 0: +6.65%, 0.5: +6.25%, 1: +5.99%, 2: +5.18%, 5: +3.39%, 10:
  +0.29%, 20: -6.39%; break-even cost **10.31 bps (10.3x the assumed cost)**; random timing: beats
  **74%** of 200 draws (median +4.19%, 5-95% +0.17%..+8.25%); hold with the same exposure +2.72%.
- Deflated Sharpe **0.862** with **3** trials logged on XAUUSDc over this period. Checks: net
  positive ok, >=100 trades ok, positive folds NO, cost 2x ok, DSR NO, drawdown ok, random timing
  NO. Model layer: mean rank IC **0.0224**, HAC t 0.72, p 0.472, IC>0 in 48% of 129 weekly periods.
- What was learned: a long-only Keltner breakout latch was the first gold rule with positive gross
  and a 2:1 payoff; the edge was real enough to survive 10x costs, but timing was not selective
  enough to beat most random shifts of its own signal and 5 of 30 folds were not positive enough.
