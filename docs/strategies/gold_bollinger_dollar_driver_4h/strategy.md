---
status: inconclusive
signature: long-only Bollinger %B trend latch (20-bar, 2-sigma; entry close above %B 0.7 with 3-bar %B rise, volume ratio 3/24 >= 1.0, EURUSD 6-bar return positive and gold-EURUSD 60-bar return correlation above 0.2; exit %B below 0.5 or correlation below 0) with ATR stop and take-profit from the risk profile
style: swing
timeframe: 4h
assets: [XAUUSDc]
volume: ticks
trials: 1
---
# Gold Bollinger %B trend with dollar-driver confirmation (EURUSD context), 4h long-only

## Description
Gold is priced in dollars and normally moves with EURUSD when the dollar weakens. This strategy
trades 4-hour gold bars only when a Bollinger %B uptrend is confirmed by the dollar driver: the
close must sit in the upper part of the 20-bar 2-sigma Bollinger channel (%B above 0.7) and be
improving over the last 3 bars, with 3-bar activity volume at least the 24-bar average, while
EURUSD's 6-traded-bar return is positive (dollar weakening) and the rolling 60-bar correlation of
gold and EURUSD 4-hour returns is above 0.2 (the anti-dollar link is intact). The long state is
latched until Bollinger %B falls below 0.5 or the rolling correlation breaks below zero; then the
state goes flat. ATR stops and take-profit come from the risk profile. Long-only.

## Timeframes
Entry timeframe (decision cadence): 4h; gold indicators and the ATR of the risk profile are measured
on 4h bars. Cross-asset reference: EURUSDc 4h bars (context only, never traded or simulated).

## Cross-asset context
Reference asset: EURUSDc, the euro-dollar OTC CFD from the same Dukascopy 1-minute source (stored in
the workspace as its own asset, declared for resolution; it is not in `universe.symbols` and the
backtest simulates only XAUUSDc). Economic link: gold is quoted in USD, so dollar weakness (EURUSD
rising) is a direct tailwind for gold and both respond to the same real-rate/Fed-expectations
factor. It is used as a **driver and regime filter**: EURUSD's 6-traded-bar return is the driver
confirmation (positive = dollar weakening) and the rolling 60-bar correlation of gold and EURUSD
4-hour returns minus its zero threshold is the regime test (above 0.2 on entry, exit below 0).
The correlation window is 60 aligned traded 4-hour observations (about 10 trading days; standard
error ~0.13), fixed before any validation run; the entry/exit thresholds are fixed economic priors
of the sign/strength of the dollar link. EURUSD trades on the same 24x5 OTC session and its bars
are joined on the close timestamp (same UTC grid). Its volume is the same Dukascopy activity/tick
proxy and is not used; only its closes enter the features. Coverage and source are recorded in
`research.md`.

## Features (the X axis)
All gold windows end at the close of the decision bar and are computed on traded gold 4h bars only
(positive activity volume), never on flat closed-session bars.

- `bollinger_trend.pctb_20_4h`: Bollinger %B, `(close - (SMA20 - 2σ20)) / (4σ20)` on traded gold 4h
  closes (20-bar SMA and sample standard deviation). Progression: the close's location inside its
  recent volatility envelope replaces a static price level; above 0.7 means price is pressing the
  upper part of the channel.
- `bollinger_trend.pctb_delta_3_4h`: `%B[t] - %B[t-3]`, the 3-bar change of %B. Progression: the
  direction and speed of the move inside the channel replaces the level alone; positive means the
  close is still improving relative to the band path.
- `volume_participation.vol_ratio_3_24_4h`: mean activity volume of the last 3 traded bars divided
  by the mean of the last 24. Progression: recent participation relative to its own norm replaces a
  single-bar volume threshold; at least 1.0 says the move is not a thin print.
- `dollar_driver.eurusd_ret_6_4h`: EURUSD close-to-close return over the last 6 traded EURUSD 4h
  bars, in percent (about one trading day), aligned by close timestamp. Progression: recent dollar
  move over a window replaces a static level; positive = dollar weakening tailwind for gold.
- `dollar_driver.eurusd_corr_60_4h`: rolling Pearson correlation of the 4-hour returns of gold and
  EURUSD over the last 60 aligned traded observations. Regime progression: positive values say the
  anti-dollar co-movement that makes EURUSD a valid driver for gold is intact; below zero the
  linkage has broken and the strategy stands aside.

## Rules
Pre-registered, fixed before any validation window was run:

- Entry trigger at a traded gold 4h close `t`: `pctb_20_4h > 0.7` and `pctb_delta_3_4h > 0` and
  `vol_ratio_3_24_4h >= 1.0` and `eurusd_ret_6_4h > 0` and `eurusd_corr_60_4h > 0.2`.
- Exit trigger while long: `pctb_20_4h < 0.5` or `eurusd_corr_60_4h < 0.0`.
- The long state is latched on traded gold bars: it turns on at an entry trigger when flat and off
  at an exit trigger; otherwise it keeps its previous value. Long only (no short side).
- The wanted side is +1 only on traded gold bars whose close timestamp (the execution time of the
  next bar's open) is inside the OTC CFD session (Sunday 22:00 UTC to Friday 21:00 UTC, daily break
  21:00-22:00 UTC); otherwise side is 0.
- The shared harness enters at the next bar's open and re-enters after a stop or take-profit while
  the state remains on; ATR(14) on 4h, stop 2.0 ATR, take-profit 4.0 ATR, break-even overlay,
  sizing, fees, slippage, kill switches and the account come from `setup.yaml` and
  `risk_profile.yaml`.

## Data
XAUUSDc (gold vs USD OTC CFD, Exness cent-account symbol; Dukascopy XAUUSD 1-minute bid candles as
free source), `generic_bars_csv` source, 4-hour time bars. Evaluation period [2022-09-01, 2026-09-01)
with 30 walk-forward folds of 180D train / 30D validation (validation 2024-03-15 .. 2026-08-31, 900
days); holdout [2026-09-01, 2026-12-15) sealed, never fetched or read. EURUSDc reference: Dukascopy
EURUSD 1-minute bid candles, 2022-09-01 .. 2026-08-31, 1461 validated days, same `generic_bars_csv`
source; context only. Volume is a tick/activity proxy (`volume_ticks`), authorized by the user
because OTC gold has no free real traded volume.

## Expected risks
- The dollar-gold correlation is unstable; safe-haven or central-bank episodes can make gold rally
  while EURUSD falls, and the filter will sit out or exit early.
- Bollinger %B above 0.7 can mark an exhausted extension rather than a trend start, and the 3-bar
  rise condition can keep the state off during steady band walks.
- Volume is Dukascopy's OTC feed activity (not real traded size); the participation filter can be
  distorted by feed update rates.
- Results exclude daily CFD swaps/financing; the spread is an estimated 1.0 bps one-way cost.

## Conclusions   <!-- written when the run ends -->
Status: **inconclusive** (positive net return after costs, 157 trades, 4/7 criteria met; fails
positive fold share, Deflated Sharpe and random timing). Weak candidate, not profitable.

Backtest run `2515e12264ec`, 30 validation windows of `fwd_ret_24h` (2024-03-15 .. 2026-08-31, 900
days); model run `69a899aa4352` (5 features). Volume is the authorized tick/activity volume proxy
(`volume_ticks`); the 1.0 bps one-way cost is an estimated half-spread mix (maker 0.5 / taker 0.5
bps + 0.5 bps slippage); daily swaps/financing are excluded. EURUSDc was context only (not traded,
no costs on it; Dukascopy EURUSD 1m bars, 1461 validated days 2022-09-01..2026-08-31).

- Net return compounded **+4.07%** (annualized +1.63%); gross **+10.36 USD** before costs, fees
  0.67 + slippage 0.61 USD; 157 trades, hit rate 43.95%, expectancy +0.0578, average win 0.5414 /
  average loss -0.3214, 0 skipped by minimum lot.
- Positive folds: **15/30** (50.0%, below 60%); Sharpe annualized **+0.75**; maximum drawdown 0.99%;
  average exposure 3.35%.
- Cost sweep (one-way bps: net): 0: +4.59%, 1: +4.07%, 2: +3.49%, 5: +1.92%, 10: -0.61%, 20:
  -5.92%; break-even cost **8.45 bps (8.5x)**; random timing: beats **55%** of 200 draws (median
  +3.69%, 5-95% +0.30%..+7.71%); hold with the same exposure +2.68%.
- Deflated Sharpe **0.310** with **5** trials logged on XAUUSDc over this period. Checks: net
  positive ok, >=100 trades ok, positive folds NO, cost 2x ok, DSR NO, drawdown ok, random timing
  NO. Model layer: mean rank IC **0.0237**, HAC t 0.65, p 0.519, IC>0 in 53% of 129 weekly periods.
- What was learned: adding the EURUSD dollar-driver and correlation-regime filter to a Bollinger %B
  trend state cut both exposure and performance relative to the plain VWAP/Keltner trend states
  (net +4.07% vs +10.86%/+5.99%); the reference asset did not add edge in this sample.
