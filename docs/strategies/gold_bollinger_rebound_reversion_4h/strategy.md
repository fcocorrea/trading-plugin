---
status: inconclusive
signature: long-only Bollinger channel rebound event - close near the lower part of the 20-bar 2-sigma channel (%B between 0.1 and 0.35) with a positive 1-bar %B change and 3-bar vs 24-bar activity-volume ratio at most 1.2, held for a fixed 6 traded 4h bars; ATR stop and take-profit from the risk profile
style: swing
timeframe: 4h
assets: [XAUUSDc]
volume: ticks
trials: 1
---
# Gold Bollinger channel rebound reversion, 4h long-only event

## Description
An orderly dip near the lower part of the Bollinger channel that has just stopped falling tends to
snap back toward the channel middle. On 4-hour traded gold bars, the strategy measures Bollinger %B
(20-bar SMA, 2-sigma bands) and its one-bar change. When %B is between 0.1 and 0.35 (close in the
lower part of the channel but no longer at the very bottom) and %B has turned up, while the last
3 bars' activity volume is at most 1.2 times the 24-bar mean (an orderly dip, not a violent
climax), it buys at the next open and holds the event for a fixed 6 traded 4h bars (about one
trading day), then exits at the next open. Events do not overlap: while a 6-bar hold is active,
new triggers are ignored. ATR stops and take-profit come from the risk profile. Long-only.

## Timeframes
Entry timeframe (decision cadence): 4h; all indicators and the ATR of the risk profile are measured
on 4h bars. Single-timeframe strategy.

## Features (the X axis)
All windows end at the close of the decision bar and are computed on traded 4h bars only (positive
activity volume), never on the flat closed-session bars.

- `bollinger_channel.pctb_20_4h`: Bollinger %B, `(close - (SMA20 - 2σ20)) / (4σ20)` on traded gold
  4h closes (20-bar SMA and sample standard deviation). Progression: the close's location inside
  its recent volatility envelope, between 0.1 and 0.35 on entry; it replaces a static support
  price with a volatility-scaled position in the channel.
- `bollinger_channel.pctb_delta_1_4h`: `%B[t] - %B[t-1]`, the one-bar change of %B. Progression:
  the turn back up inside the lower channel replaces the level alone; positive says the close
  stopped falling relative to its channel.
- `volume_participation.vol_ratio_3_24_4h`: mean activity volume of the last 3 traded bars divided
  by the mean of the last 24. Progression: recent participation relative to its own norm replaces a
  single-bar volume threshold; at most 1.2 says the dip is orderly (not a volatile selling climax
  whose continuation risk is different).

## Rules
Pre-registered, fixed before any validation window was run:

- Entry trigger at a traded 4h close `t`: `0.1 < pctb_20_4h < 0.35` and `pctb_delta_1_4h > 0` and
  `vol_ratio_3_24_4h <= 1.2`.
- Fixed time exit: the event holds the long side for 6 traded 4h bars and then is flat; while a
  hold is active new triggers are ignored (non-overlapping events). Long only (no short side).
- The wanted side is +1 only on traded bars whose close timestamp (the execution time of the next
  bar's open) is inside the OTC CFD session (Sunday 22:00 UTC to Friday 21:00 UTC, daily break
  21:00-22:00 UTC); otherwise side is 0.
- The shared harness enters at the next bar's open and re-enters after a stop or take-profit while
  the side is on; ATR(14) on 4h, stop 2.0 ATR, take-profit 4.0 ATR, break-even overlay, sizing,
  fees, slippage, kill switches and the account come from `setup.yaml` and `risk_profile.yaml`.

## Data
XAUUSDc (gold vs USD OTC CFD, Exness cent-account symbol; Dukascopy XAUUSD 1-minute bid candles as
free source), `generic_bars_csv` source, 4-hour time bars. Evaluation period [2022-09-01, 2026-09-01)
with 30 walk-forward folds of 180D train / 30D validation (validation 2024-03-15 .. 2026-08-31, 900
days); holdout [2026-09-01, 2026-12-15) sealed, never fetched or read. Volume is a tick/activity
proxy (`volume_ticks`), authorized by the user because OTC gold has no free real traded volume.

## Expected risks
- If gold enters a strong downward trend, buying dips inside the channel catches a falling knife;
  the fixed 6-bar exit can realize several consecutive losses.
- In a strong bull trend the channel rarely visits the lower part, so the sample can be small and
  concentrated in corrections.
- Volume is Dukascopy's OTC feed activity (not real traded size); the orderly-dip filter can be
  distorted by feed update rates.
- Results exclude daily CFD swaps/financing; the spread is an estimated 1.0 bps one-way cost.

## Conclusions   <!-- written when the run ends -->
Status: **inconclusive** (positive net return after costs, 166 trades, 5/7 criteria met; fails
Deflated Sharpe and random timing). Candidate only, not profitable.

Backtest run `29e649918f7d`, 30 validation windows of `fwd_ret_24h` (2024-03-15 .. 2026-08-31, 900
days); model run `83198a05f408` (3 features). As disclosed in `research.md`, the event shape was
screened on pre-validation training slices (2020-01-01..2024-03-15, no validation window read)
before this single logged trial, so the engine DSR is optimistic. Volume is the authorized
tick/activity volume proxy (`volume_ticks`); the 1.0 bps one-way cost is an estimated half-spread
mix (maker 0.5 / taker 0.5 bps + 0.5 bps slippage); daily swaps/financing are excluded.

- Net return compounded **+2.37%** (annualized +0.96%); gross **+6.74 USD** before costs, fees
  0.72 + slippage 0.71 USD; 166 trades, hit rate 57.23%, expectancy +0.0320, average win 0.3094 /
  average loss -0.3392, 17 skipped by minimum lot.
- Positive folds: **18/30** (60.0%, at the minimum and passing); Sharpe annualized **+0.48**;
  maximum drawdown 1.95%; average exposure 2.85%.
- Cost sweep (one-way bps: net): 0: +3.01%, 1: +2.37%, 2: +1.58%, 5: -0.36%, 10: -3.45%, 20:
  -9.37%; break-even cost **4.49 bps (4.5x)**; random timing: beats **84%** of 200 draws (median
  -0.14%, 5-95% -3.55%..+3.90%); hold with the same exposure +2.27%.
- Deflated Sharpe **0.085** with **7** trials logged on XAUUSDc over this period. Checks: net
  positive ok, >=100 trades ok, positive folds ok, cost 2x ok, DSR NO, drawdown ok, random timing
  NO. Model layer: mean rank IC **0.0003**, HAC t 0.01, p 0.993, IC>0 in 44% of 129 weekly periods.
- What was learned: the lower-channel rebound event had a 57% hit rate and beat 84% of random
  shifts of its own signal, but the edge was too small (Sharpe 0.48, DSR 0.085) and 17 signals were
  skipped by the minimum lot; event-driven mean reversion remains weaker than the trend latches.
