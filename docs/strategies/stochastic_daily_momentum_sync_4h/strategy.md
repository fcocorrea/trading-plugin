---
status: inconclusive
signature: daily slow stochastic %K above %D with 4h slow stochastic %K above %D and above 50 on relative-volume participation; direct long/short state; ATR stop and take-profit from the risk profile
style: swing
timeframe: 4h
assets: [LINKUSDT]
volume: real
trials: 1
---
# Stochastic daily momentum sync, 4h

## Description
The slow stochastic oscillator places the close inside its recent high-low range and smooths it
(Murphy 10.5); %K above %D means the smoothed close location is still improving relative to its
own three-bar average. The strategy reads the closed daily stochastic as the macro momentum
filter and the 4h stochastic as the decision-cadence trigger: both %K lines must be above their
%D lines, the 4h %K must be above 50 (in the upper half of its range), and three-bar volume must
be at least 0.8x its 24-bar mean. It rides that state until either timeframe loses the alignment
or the 4h %K falls back through 50. ATR stops and take-profit come from the risk profile.

## Timeframes
Entry timeframe (decision cadence): 4h; the 4h stochastic state and volume progression are the
trigger and ATR is measured on 4h bars. Larger timeframe: 1d, read through the last **closed**
daily bar (`mtf.on_closed`), for the daily stochastic regime. The daily bar is not forming in this
strategy.

## Features (the X axis)
All windows end at the close of the decision bar.

- `daily_stochastic.k_1d`, `d_1d` (closed 1d, 14-period slow stochastic 3/3): where the daily
  close sits in its 14-day range, smoothed; describes the path of the last two weeks, not one
  close.
- `daily_stochastic.k_minus_d_1d` (closed 1d): momentum of that location; its sign says whether
  the daily close is still improving within its range.
- `intraday_stochastic.k_4h`, `d_4h` (4h, 14-period slow stochastic 3/3): the same location on
  the decision cadence.
- `intraday_stochastic.k_minus_d_4h` (4h): sign of improving vs deteriorating intraday momentum.
- `intraday_stochastic.rel_volume_24_4h`, `volume_trend_3_4h` (4h): participation relative to
  its recent norm.

## Rules
Pre-registered, fixed before any validation run:

- Long state at close `t`: `k_minus_d_1d > 0` and `k_minus_d_4h > 0` and `k_4h > 50` and
  `volume_trend_3_4h >= 0.8`.
- Short state is the mirror: `k_minus_d_1d < 0` and `k_minus_d_4h < 0` and `k_4h < 50` and
  `volume_trend_3_4h >= 0.8`.
- Otherwise flat. The shared harness enters at the next bar's open and re-enters after a stop or
  take-profit while the state remains on; ATR(14), stop 2.0 ATR, take-profit 4.0 ATR, break-even
  overlay, sizing, fees, slippage and kill switches come from `setup.yaml` and `risk_profile.yaml`.

## Data
LINKUSDT, Binance USD-M perpetual, aggTrades from `binance_um_futures` (free, public, checksummed),
4-hour time bars with real base volume. Evaluation period [2025-10-01, 2026-09-01); holdout
[2026-09-01, 2026-12-13) sealed, never fetched or read. Folds: 6 walk-forward, 90D train / 35D
validation, label `fwd_ret_24h`, purge 24h; 210 validation days (1260 4h bars).

## Expected risks
- Stochastic oscillators sit near 100 in a persistent trend, so %K and %D can stay nearly equal
  and the strict `k_minus_d > 0` condition can keep the state flat for long stretches.
- In ranges the crossovers flip repeatedly at both ends and pay round trips.
- Two smoothed oscillators on two timeframes are highly autocorrelated; the 4h state is not an
  independent confirmation of the daily state.
- Results exclude perpetual funding; the spread is an estimated 1.0 bps half spread.

## Conclusions   <!-- written when the run ends -->
Status: **inconclusive** (positive after costs but fails three of the seven criteria; strongest strategy of the run and a candidate only, not profitable).

Run `f9b8b5d073ca`, 6 validation windows of `fwd_ret_24h`, 2026-02-03 .. 2026-08-31, 210 days,
1260 bars. Volume real; estimated spread 1.0 bps per fill; results exclude funding.

| fold | val window | net |
|---|---|---|
| 1 | 2026-02-03 .. 2026-03-10 | +2.07% |
| 2 | 2026-03-10 .. 2026-04-14 | +0.08% |
| 3 | 2026-04-14 .. 2026-05-19 | -1.69% |
| 4 | 2026-05-19 .. 2026-06-23 | -0.49% |
| 5 | 2026-06-23 .. 2026-07-28 | +1.14% |
| 6 | 2026-07-28 .. 2026-08-31 | +0.96% |
| **compounded** | | **+2.03%** |

- 110 trades (needed 100), hit rate 37.3%, expectancy +0.0187, average win 0.4789 / average loss -0.2547 (ratio 1.88).
- Costs 2.4763 fees + 0.4898 slippage on gross **+5.0272**; break-even 10.13 bps (1.7x the assumed 6 bps; needs 12 bps for 2x).
- Random timing with the same exits: beats 85% of 200 draws (median -2.44%, 5-95% -9.86% .. +5.90%).
- Holding with the same exposure: +0.80%.
- Deflated Sharpe 0.026 with 28 trials logged on LINKUSDT over this period; Sharpe annualized +0.56; maximum drawdown 2.12%, below the 15% ladder level.
- Model layer (run `ec3da6a313a1`): mean rank IC **0.1422**, HAC t 2.94, p 0.006, IC > 0 in 71% of the 31 weekly periods (time-series, 7D period).

Checked criteria: see the backtest verdict; the strategy is **not profitable** under the seven criteria. **What was learned.** The only positive net return of the run (+2.03%), with 110 trades, 4/6 positive folds, a 2.12% max drawdown, a 1.88 payoff ratio and the 85th percentile against random timing. It fails the cost multiple (10.13 bps = 1.7x, needs 12 bps), the Deflated Sharpe (0.026 with 28 accumulated trials) and the random-timing threshold (85% vs 95%). It was reviewed as a candidate; it is not profitable.
