---
status: inconclusive
signature: long-only Hull Moving Average trend latch (close above the 24-traded-bar HMA with a positive 6-bar HMA slope and 3-bar vs 24-bar activity-volume ratio at least 1.0), latched until the close falls below the HMA; ATR stop and take-profit from the risk profile
style: swing
timeframe: 4h
assets: [XAUUSDc]
volume: ticks
trials: 1
---
# Gold Hull Moving Average trend, 4h long-only

## Description
The Hull Moving Average (HMA) is a weighted moving average designed to reduce lag while smoothing
noise: `HMA(n) = WMA(sqrt(n))` applied to `2 * WMA(n/2) - WMA(n)`. On 4-hour traded gold bars the
strategy uses a 24-bar HMA (about four trading days) and its 6-bar slope (one trading day). When a
close sits above a rising HMA and the last 3 bars' activity volume is at least the 24-bar mean, the
long state latches on; it stays on until a close falls below the HMA. ATR stops and take-profit
come from the risk profile. Long-only because gold has secular positive demand and positive carry
asymmetry.

## Timeframes
Entry timeframe (decision cadence): 4h; all indicators and the ATR of the risk profile are measured
on 4h bars. Single-timeframe strategy.

## Features (the X axis)
All windows end at the close of the decision bar and are computed on traded 4h bars only (positive
activity volume), never on the flat closed-session bars.

- `hma_trend.hma_dist_24_4h`: `(close / HMA24 - 1) * 100`, percent distance above the 24-traded-bar
  Hull Moving Average. Progression: the price path relative to a low-lag weighted-average trend
  replaces a static moving-average level; positive means price leads the adaptive trend line.
- `hma_trend.hma_slope_6_4h`: `(HMA24[t] / HMA24[t-6] - 1) * 100`, the HMA's percent change over the
  last 6 traded bars (one trading day). Progression: the velocity of the low-lag trend line replaces
  its level; positive says the trend is still rising.
- `volume_participation.vol_ratio_3_24_4h`: mean activity volume of the last 3 traded bars divided
  by the mean of the last 24. Progression: recent participation relative to its own norm replaces a
  single-bar volume threshold; at least 1.0 says the move is not a thin print.

## Rules
Pre-registered, fixed before any validation window was run:

- Entry trigger at a traded 4h close `t`: `hma_dist_24_4h > 0` and `hma_slope_6_4h > 0` and
  `vol_ratio_3_24_4h >= 1.0`.
- Exit trigger while long: `hma_dist_24_4h < 0` (close below HMA24).
- The long state is latched on traded bars: it turns on at an entry trigger when flat and off at an
  exit trigger; otherwise it keeps its previous value. Long only (no short side).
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
- In range-bound or corrective markets the low-lag HMA whipsaws around price, latching on and off
  and paying small losses.
- The HMA exit can cut a winner early on noise and re-enter higher.
- Volume is Dukascopy's OTC feed activity (not real traded size); the participation filter can be
  distorted by feed update rates.
- Results exclude daily CFD swaps/financing; the spread is an estimated 1.0 bps one-way cost.

## Conclusions   <!-- written when the run ends -->
Status: **inconclusive** (positive net return after costs, 214 trades, **6/7 criteria met**; only
Deflated Sharpe fails at 0.940 < 0.95). Strongest candidate of the run, but not profitable under
the pre-registered criteria.

Backtest run `113c1d411c19`, 30 validation windows of `fwd_ret_24h` (2024-03-15 .. 2026-08-31, 900
days); model run `0f59ee134fee` (3 features). As disclosed in `research.md`, HMA24 was screened on
pre-validation training slices (2020-01-01..2024-03-15, no validation window read) before this
single logged trial, so the engine DSR of 0.940 (already below 0.95) is optimistic because the
extra training search is not counted. Volume is the authorized tick/activity volume proxy
(`volume_ticks`); the 1.0 bps one-way cost is an estimated half-spread mix (maker 0.5 / taker 0.5
bps + 0.5 bps slippage); daily swaps/financing are excluded.

- Net return compounded **+8.06%** (annualized +3.19%); gross **+19.34 USD** before costs, fees
  0.93 + slippage 0.90 USD; 214 trades, hit rate 50.93%, expectancy +0.0818, average win 0.3392 /
  average loss -0.1854 (payoff 1.83), 4 skipped by minimum lot.
- Positive folds: **22/30** (73.3%, passes >=60%); Sharpe annualized **+1.53**; maximum drawdown
  0.85% (below the 15% ladder stop); average exposure 3.04%.
- Cost sweep (one-way bps: net): 0: +9.01%, 0.5: +8.46%, 1: +8.06%, 2: +6.79%, 5: +4.37%, 10:
  +0.31%, 20: -7.82%; break-even cost **10.41 bps (10.4x the assumed cost)**; random timing: beats
  **98%** of 200 draws (median +2.89%, 5-95% -0.94%..+7.35%); hold with the same exposure +2.43%.
- Deflated Sharpe **0.940** with **8** trials logged on XAUUSDc over this period. Checks: net
  positive ok, >=100 trades ok, positive folds ok, cost 2x ok, **DSR NO (0.940 < 0.95)**, drawdown
  ok, random timing ok. Model layer: mean rank IC **0.0739**, HAC t 2.30, p 0.023, IC>0 in 61% of
  129 weekly periods.
- What was learned: the lag-reduced HMA trend latch was the best gold rule of the run: 22/30
  positive folds, 97.5th percentile against random timing, 10.4x break-even and positive model IC.
  It misses profitability only on Deflated Sharpe (0.940 vs 0.95) with 8 trials, by 0.010; because
  the HMA length was selected on training slices, the honest reading is a strong candidate, not a
  profitable strategy. A frozen-pipeline evaluation on new months (or the sealed holdout if the
  user asks) would be the next evidence.
