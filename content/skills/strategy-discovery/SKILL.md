---
name: strategy-discovery
description: Discovers profitable trading strategies from data. Picks or takes the asset, timeframes and style (scalping, day trading, swing), on a single timeframe or on several at once (a macro view, a setup view and an entry view), and optionally reads another asset as context (cross-asset correlation), proposes strategies built on volume and technical indicators (moving averages, oscillators, VWAP, bands, candles; Murphy's technical analysis), implements each one in Python, backtests it with costs, and repeats with a fixed budget without repeating strategies already evaluated. Use when the user asks to find, discover or propose a profitable strategy, or to backtest a technical-indicator strategy.
{{#claude}}
user-invocable: false
{{/claude}}
---
# Strategy discovery

The goal is a strategy whose edge survives costs out of sample, not the best backtest of many tries. The loop below is allowed to end with "no profitable strategy found": that is a valid result and it gets documented like any other.

Every rule of the plugin applies: `experiment-design` (versioned setup, sealed holdout, search accounting), `data-schema` (volume), `execution-model` (no look-ahead, costs), `risk-management` (sizing and exits) and `trading-metrics` (layers, Deflated Sharpe).

## Inputs

**Assets.** The user's, if given. Otherwise choose one: first among the assets already declared in the workspace (`trading-engine assets`), else propose one on a market that is `implemented` (`trading-engine markets` lists them) and declare it with `{{command_prefix}}add-asset`. Say what you chose and why.

**Data.** Check what is stored with `trading-engine check-data <SYMBOL>`, adding `--stream bars_1m` when the asset is stored as one-minute bars: without it the command looks only at the trades and reports a minute store as missing. If data is missing, download it from a free source the engine downloads by itself (today Binance USD-M `aggTrades`, which has real volume) with `trading-engine fetch`, one day first, then the range.
- To explore or to cover long periods cheaply, fetch with `--stream bars_1m`: it stores one-minute bars (with their tick count) instead of the trades, a few KB per day, and the experiments read it at any cadence that is a whole number of minutes.
- Other free providers (Dukascopy, HistData, TrueFX, Tickstory, ForexSB, a platform export) deliver files that the user downloads. Trades or quotes enter through `generic_csv`, one-minute OHLCV bars through `generic_bars_csv` (fetched with `--stream bars_1m`); formats in the `add-source` skill. Both work only on a market that is `implemented`. If the market is not, say so; never bypass the check.
- Their forex and CFD volume is usually a tick count (`generic_bars_csv` always is). Real volume is the rule; tick volume (`volume_ticks`) is used only if no source gives real volume and the user authorizes it (`data-schema`).
- Never use paid sources without the user's authorization.

**Markets that close.** Bars are built on a continuous 24x7 grid: a bar without trades is filled with the last close and zero volume, so on a 24x5 market such as `otc_cfd` every weekend and every daily break is a run of flat bars. The backtest fills orders only on tradable bars, those that traded inside the market's session. An entry or exit wanted during a closed market waits for the first bar that trades and fills at its open, where the weekend gap lands, and stops are not checked until then. Therefore:
- `signals` decides on what it sees. The side wanted on the last bar before the reopening is the one that executes, so a strategy that reads flat bars is acting on stale data. A strategy that wants to be flat over the weekend says so and exits on the last bar that trades.
- Windows, counts and slopes are measured over bars that traded (filter on `volume > 0` before the rolling operation), or the strategy says why the closed hours belong in them. An RSI or a slope that runs across a weekend of flat bars measures the calendar, not the market.
- The backtest reports how many bars of the validation windows were not tradable.
- Funding (crypto perpetuals) and swap (`otc_cfd`) are not modeled: results exclude them and say so.

**Style and timeframes.** A strategy reads the market at one scale or at several, from the macro to the micro, the way a discretionary trader does. If the user names the timeframes, use them. If not, choose them from the style and the hypothesis, and say what you chose and why. The timeframes come from `catalog/timeframes.yaml`.

| Style | Entry timeframe (decision cadence) | Typical stacks, macro to micro | Holding |
|---|---|---|---|
| Scalping | 1m, 5m | 15m, 5m, 1m or 15m, 5m | minutes |
| Day trading | 15m, 1h | 4h, 1h, 15m or 1d, 4h, 1h | within the day |
| Swing | 4h, 1d | 1d, 4h | days |

The stacks are examples, not a menu: any stack in which each timeframe is a whole multiple of the one below is allowed, and a strategy on one timeframe is as valid as one on three.

- **The entry timeframe is the decision cadence** (`decision.cadence` in `setup.yaml`). Its bar must be closed to decide, the order fills at the next open, and the ATR of the risk profile (the stop buffer or the ATR stop, the break-even cushion) is always measured on it. A longer entry timeframe than the style needs only costs more edge, so prefer the longest one that still gives the style's holding time.
- **Larger timeframes are views of the market, and they may use the bar still forming.** A macro read does not need the higher bar to be closed: the 4h candle in progress, the day's range so far, the volume of the current hour against the previous ones are legitimate inputs. Closed higher bars are available too, and the strategy says which view each feature uses.
- **Each timeframe has its own analysis, and the analysis is the strategy.** One timeframe can host several analyses (trend and volume), and the same analysis can run on several timeframes (RSI on 15m and on 1h). Examples: 4h for trend, 1h for setup, 15m for entry; or 1h for the volume trend and 15m for the oscillator. Every analysis is declared with its timeframe, its window and its purpose (see `strategy.md`).
- Costs weigh more as the entry timeframe shortens. With trades only the spread is estimated, so a scalping edge must survive the cost sweep with margin.

## Several timeframes in one experiment

The engine loads and simulates one cadence per experiment, so the entry timeframe is the decision cadence and the larger ones are derived from the same bars with `trading_engine.mtf`. Never load a second cadence by hand and never resample with a function of your own: the helper aligns by close time and guarantees that row t reads only rows <= t.

```python
import polars as pl
from trading_engine import mtf

BASE = "15m"   # entry timeframe, the decision cadence of setup.yaml

def trend_4h(bars):
    forming = mtf.forming_bars(bars, BASE, "4h")             # the 4h candle in progress: 4h_open, 4h_high, 4h_close...
    ema = mtf.on_closed(bars, BASE, "4h",                    # an indicator on the closed 4h bars, held between closes
                        lambda s: s.select(pl.col("close").ewm_mean(span=50, adjust=False).alias("ema_50")))
    return pl.DataFrame({"4h_gap_ema_50": forming["4h_close"] / ema["4h_ema_50"] - 1})
```

To measure a distance in ATR of the entry timeframe, the same ATR the backtest uses for stops and size, divide by `trading_engine.indicators.atr(bars, period)` with the `volatility.period` of the risk profile.

- `forming_bars(bars, base, higher)`: the higher bar that contains each row, aggregated up to that row (open, running high and low, close so far, volume so far, `bars_in_bucket`).
- `closed_bars(bars, base, higher)`: the last higher bar already closed at each row, held until the next close (null until the first complete one).
- `on_closed(bars, base, higher, indicator)`: runs a causal `indicator(series)` on the series of closed higher bars and aligns its columns to the decision rows. Use it for EMA, RSI, ATR of the higher timeframe or a volume trend; combine it with `forming_bars` when the strategy also reads the candle in progress.
- Higher bars follow the UTC grid: a 1d bar runs from 00:00 to 24:00 UTC, not along the forex trading day that starts at 22:00 UTC, and on a market that closes it includes the flat bars of the break (see Markets that close). Say so in `strategy.md` when the strategy reads a daily view of such a market.
- Name every feature with its timeframe as a prefix, the convention of the helpers (`4h_ema_50`, `1h_rsi_delta_5`), and declare the lookback in decision bars in `setup.yaml`: a 50-bar EMA on 4h over a 15m entry is 50 x 16 = 800 bars, 816 when the data starts in the middle of a 4h bar (that first bar is never closed).
- The causality checks of the engine (`LookAheadError`) recompute everything on truncated histories, so a view that reads the future is refused, forming bars included. Add to `test_strategy.py` the same truncation test the single-timeframe strategies have.
- Run the tests of an experiment with `trading-engine test experiments/<name>`: it uses the engine's interpreter, where `trading_engine` is importable.
- **The stack is part of the pre-registration.** The timeframes, the analysis on each and the view (forming or closed) are fixed in `strategy.md` before the backtest, because each alternative stack is a different strategy and a trial for the Deflated Sharpe. Counting entries to choose a threshold is allowed, as for any strategy; trying stacks until one works is not.
- A wider stack multiplies the degrees of freedom: add a timeframe only if you can say what it sees that the others do not.

## Volume

Volume measures the conviction behind a move: a breakout on heavy volume and the same breakout on thin volume are different signals. Every strategy uses volume explicitly (confirmation, divergence, climax, VWAP, buy/sell flow from `buy_volume` and `sell_volume`). The volume rules are in `references/murphy.md`. If the experiment runs on `volume_ticks`, say so in the strategy document and in every result.

## Features: progressions, not levels

The independent variables (the X axis) are where the pattern lives. On a time series a snapshot of one bar says little about what the market is doing; its trajectory over a window does. Every proposed strategy builds its signal on temporal dynamics, not on isolated absolute thresholds.

- **Progression over a static level.** Do not ground the edge in a level read on the current bar alone (RSI at 32, price at a support line, volume above the average of one bar). Describe the behavior through a window: RSI falling from 54 to 24 over 5 bars, price losing a support after four lower highs, volume expanding for three bars while price stalls.
- **Recommended dynamic families** (all causal, all columns of `features.py` with role `signal`):
  - *Deltas and cumulative changes.* $\Delta X_t = X_t - X_{t-k}$ in points or percent, cumulative return, and the cumulative rise or fall over the last N bars.
  - *Slope, velocity and acceleration.* First and second differences of the indicator or of price, or the slope of a rolling linear regression over the window: the same delta at a different speed is a different context.
  - *Sequence and regime structure.* Count of consecutive up or down bars, higher or lower highs and lows, compression or expansion of volatility or of the bar range, and where the current bar sits inside its recent range.
- **Windows and no look-ahead.** Every progression uses only data available at the close of the decision bar, which the engine enforces (`LookAheadError`). With several timeframes, a larger timeframe may be read through its forming bar (see the section on several timeframes), which is still data available at that close. Declare the lookback length and the time unit next to the feature, both in `features.py` and in `strategy.md`: `rsi_delta_5` is `rsi[t] - rsi[t-5]` on 1h bars, and the name says it. A window that ends before the decision bar is only acceptable if the strategy delays the entry accordingly; never shift a window to steal the extra bar.
- **Justify the context.** For each feature, state why the progression carries more information than the static level it replaces and which regime change it captures. A dynamic feature nobody can justify is just an extra degree of freedom.

Same indicator, same idea, different X axis:

```text
bad   RSI(14) < 32
      a level on one bar, no path

good  RSI(14)[t] - RSI(14)[t-5] <= -20 and RSI(14)[t] < 35
      the RSI lost at least 20 points over the 5 bars up to the close,
      and the fall ended near the low band
```

The first fires whenever the level is reached, whatever the route; the second asks for the direction and the speed of the move that produced it, which is the actual momentum event.

## Cross-asset context (optional)

A strategy can look at other assets to decide when to trade and when not to, the way a discretionary trader looks at the dollar index before taking a risk asset. This is an option, never an obligation: a strategy on one asset is as valid as one that reads another. Consider it when choosing the strategy, and use it only if there is an economic link you can state. Do not add a second asset to make a strategy look richer: every pair, window and threshold is a degree of freedom and a trial.

Examples of links worth stating (they are examples, not a menu): a risk asset against the dollar index (when the dollar rises, risk assets tend to come under pressure, and the reverse); a commodity and the currency of its main exporter (copper and the Chilean peso, with USD/CLP falling when copper rises); real yields (10-year TIPS) and gold; a large asset and the smaller ones that follow it (BTC against ETH and SOL).

**Two uses.**
- *Driver.* The move of the other asset informs the traded one (lead-lag, beta to the other asset's return).
- *Regime.* Assets that usually move together carry information when that stops being true. A fall or a sign change in the rolling correlation of a strongly correlated pair, measured against its own longer baseline, suggests that the regime changed, and it is a reason to stand aside, to cut size or to switch the rule. Describe it as a progression, in line with the rest of the skill: the correlation of the last N returns minus the correlation of the previous M, not the level of the correlation on one date.

**Data comes first.** Before designing anything around another asset:
1. Check what is stored (`trading-engine assets`, `trading-engine check-data <SYMBOL>`, with `--stream bars_1m` for a minute store).
2. If the data is missing, ask the user: either they download it, or the agent downloads it from a free source the engine implements (`trading-engine fetch`, one day first, then the range). Say which symbol, period, cadence and source. Never use paid sources without authorization.
3. Files from other providers enter through `generic_csv`, and only on a market that is `implemented`. If the market is not implemented, say so and stop there: never bypass the check, and never replace a series with a proxy, a remembered value or an invented one.
4. Do not start the experiment until the second asset's data covers the same period as the traded asset's, holdout excluded.

**The reference asset is context only.** It is never traded, simulated or backtested: it stays out of `universe.symbols`, the backtest keeps simulating the one asset the strategy trades, and the reference asset only feeds the correlation (or beta, or lead-lag) that the strategy reads as extra information. Computing that correlation in `features.py` is fine: the strategy needs nothing more from the second asset.

**How to do it without look-ahead.** The causality checks of the engine truncate the bars of the traded asset and recompute the features. They also cover the reference asset if, and only if, the feature reads the reference series up to the last timestamp of the bars it received and not one bar further:
- `data.load.load_bars(res, start, end, "time", cadence)` reads whole UTC days: it drops the time of `start` and `end` and loads the days in `[start day, end day)`. Passing the last timestamp as `end` therefore loses that whole day, which the checks report as a `LookAheadError` (or as an empty range when the cut falls on the first day). Load the reference at the entry timeframe (or from its `bars_1m` store, much cheaper than the trades) with `start = first_ts - cadence` and `end = (last_ts - cadence).date() + 1 day`, the day after the one in which the last bar opened (bars are stamped with their close, so a bar stamped 00:00 belongs to the previous day), and then keep only the rows with `ts <= last_ts`. Resolve the reference with `catalog.resolve`; it must be declared in the workspace (`{{command_prefix}}add-asset`).
- Keep the loading in one place (the experiment's `features.py`, which `strategy.py` imports if the rules need the reference too) and cache the full range, filtering it on each call, because the checks recompute the family several times.
- Join on the close time with the last value at or before the decision close (backward as-of join). The grids always coincide because every asset is filled to a 24x7 grid, so a filled bar of a closed market looks fresh: measure staleness from the last reference bar with `volume > 0`, set a maximum, and treat an older value as missing.
- Run `trading-engine check-data <REFERENCE>` (with the stream it is stored in): the engine checks the coverage of the traded asset only. Write the coverage and source of the reference data in `research.md`, because the identity of a run hashes the traded asset's data and a re-downloaded reference series would not change it (use `--rerun` after replacing it).
- Add to `test_strategy.py` the truncation test, on the correlation columns as well.

**Rules for the analysis:**
- Correlate returns over a declared window, never price levels.
- At a decision close the other asset contributes only what was published at or before that close. Calendars differ (24x7 crypto, 24x5 currencies, exchange hours, daily series published with delay): a stale value is stale, and a daily close that is published after the decision bar does not exist yet.
- A rolling correlation is noisy, and its noise depends on its level: the standard error is about (1 - ρ²)/sqrt(N), 0.13 for ρ near 0 over 60 observations but 0.05 for ρ = 0.8, and the difference between two windows is about sqrt(2) times noisier than either. Compare correlations on the Fisher scale, z = atanh(ρ), whose standard error is 1/sqrt(N - 3) whatever the level. State the window and what difference counts as a break, and fix them in `strategy.md` before the backtest, estimated on data before the first validation window (see Frozen parameters).
- The pair, the window and the thresholds are part of the pre-registration; trying pairs until one works is data mining.
- Say in `strategy.md` where the other asset trades (its session and market), what its volume means (an index has none), and what it costs to read it (nothing is traded on it).

## Hardening the signal: five equations

Quantitative funds do not have better traders; they have better filters, better sizing and better
accounting for uncertainty. These five tools are how that is built. None of them creates an edge:
they filter a signal that already has an economic hypothesis, size it, classify the regime, stress
it and update it. Applied to noise they only make the noise look sophisticated. Formulas, causal
implementations and pitfalls: `references/quant-methods.md`.

```text
Kalman   x̂_t = x̂_{t-1} + K_t (z_t − x̂_{t-1})        denoised latent state and gap to price
GARCH    σ²_{t+1} = ω + α ε²_t + β σ²_t, ε = r − μ   one-step volatility forecast
HMM      a_ij = P(S_t = j | S_{t-1} = i)             filtered regime probabilities
MC       E[R] ≈ (1/N) Σ R_i                           distribution of outcomes, not the mean
Bayes    P(A|B) = P(B|A) P(A) / P(B)                 sequential probability that the edge is real
```

| Tool | In this plugin | Hard rule |
|---|---|---|
| Kalman filter | `features.py` family (`kalman_gap`, `kalman_slope`) | Frozen parameters; filtered state only, never the RTS smoother |
| GARCH(1,1) | `features.py` state family; entry gate (stops and size stay the profile's ATR) | Frozen fit, filter forward; a volatility forecast is not directional |
| HMM | `features.py` state family; regime gating | Frozen fit, filtered probabilities only; align states if refitted |
| Monte Carlo | Backtest baselines plus a block bootstrap of trades | Resample blocks, not i.i.d.; report percentiles and ruin probability |
| Bayesian | Prior and updating rule in `research.md`; threshold in `strategy.py` | Pre-register the prior; never condition on validation |

The order matters: signal and economic mechanism first, these tools second. Every parameter is
frozen as below, every state is filtered (never smoothed), every configuration is a trial for the
Deflated Sharpe, and the sealed holdout is not read.

**Frozen parameters.** `strategy.py` and `features.py` are one set of rules evaluated on every
validation window, and the folds roll: the training window of a fold overlaps the validation
windows of the folds before it. A parameter fitted on a later fold's training window has therefore
seen an earlier validation window. Fit every frozen value (a threshold, Kalman Q and R, GARCH or
HMM parameters, a correlation window or break, an embedded model) on data that ends before the
first validation window, such as the training window of the first fold (`check-experiment` prints
the plan), or estimate it causally on an expanding window. Write in `features.py` or `strategy.py`
the period it was fitted on.

## Models

The learner is part of the experiment: the same X with a different model is a different trial. The menu for each label lives in `training/<label>.yaml` and is governed by `experiment-design`. This section says what to reach for and when, starting from what the engine can fit today.

Implemented estimators (accepted keys of `estimator` in `training/<label>.yaml`):

| Label | Estimators |
|---|---|
| `return` | `ols`, `ridge`, `lasso`, `elastic_net`, `lightgbm` |
| `direction` | `logistic`, `lightgbm_classifier` |

The linear family is mandatory and comes first: it is the baseline every other model has to beat on rank IC. Climb only if the baseline's IC is credibly above zero, and count every menu entry as a trial.

Families and when each one fits:

| Family | Models | When it fits | Watch out |
|---|---|---|---|
| Tabular, linear | OLS, ridge, lasso, elastic net, logistic | Few features, tens of thousands of rows or fewer, interpretable baseline and coefficient signs | Misses interactions and nonlinearities; scaling is fitted inside the training window only |
| Gradient boosting, tabular | LightGBM, XGBoost, CatBoost, HistGradientBoosting, ExtraTrees, RandomForest | Nonlinear interactions between indicators and regimes, heterogeneous features, hundreds of thousands of rows | Eats trials fast; overfits small samples; tune on training windows only, shallow trees, early stopping per fold |
| Sequence and time series | 1D CNN/TCN, LSTM/GRU, PatchTST, Temporal Fusion Transformer, N-BEATS/N-HiTS | The order inside the window is the edge and hand-built deltas lose it; long windows with repeating microstructure | Needs far more data and compute; the purge still equals the horizon; fixed seeds; the tabular baseline must be beaten first |
| Reinforcement learning | PPO, SAC, DQN/Double DQN, A2C | The decision is a policy over a path: sizing, exits, when to skip, costs inside the reward | Hardest to validate: reward hacking, sim-to-real gap; one policy is one trial, judged on the same folds |
| Small sample and uncertainty | Gaussian process, SVR, kNN, calibrated classifiers | Very few rows, smooth response, prediction intervals wanted | Weak with many features; slow inference |
| Ensembles | Stacking or blending of the above, seed averaging | Stability is worth more than a peak | Report the ensemble as one trial; never pick the best of many blends |

Rules for every model, implemented or proposed:

- It trains walk-forward inside the fold plan. Scaling, feature selection and early stopping are fitted on the training window only.
- It is judged first by the label's metric (rank IC with HAC for `return`, AUC and accuracy for `direction`). `trading-engine run` stops there: its predictions never reach the backtest, which simulates only the rules of `strategy.py`. A model reaches the strategy metrics only if `strategy.py` embeds it frozen (see Frozen parameters), and then it is part of the rules.
- It never sees the holdout. One configuration is one trial. The Deflated Sharpe of the backtest counts the logged backtests only, not the menu entries of `run`, so add the configurations tried in `run` to `trials` in `strategy.md` and report both.
- Deterministic seeds and pinned versions, recorded in `research.md`. A library upgrade that changes the run id is a new experiment version.
- Deep learning and reinforcement learning are not in the engine yet. Adding one means a new estimator in `engine/trading_engine/models.py`, its tests and a new setup version; say that it is an extension and never report results from a model that was not run.

Order of escalation: linear, then gradient boosting on tabular features, then a sequence model if the window ordering still carries signal, and reinforcement learning only for policy problems the supervised models cannot express.

## Stops at the structural invalidation

When `risk_profile.yaml` sets `trade_management.stop_loss.method: structural` (`trading-engine check-risk` says which method is in force), the stop is not an ATR multiple: it sits where the market proves the hypothesis wrong. Every strategy then names that place.

- **The level is part of the hypothesis.** Ask what price would show that the reason for the trade no longer holds: for a long, the swing low the move started from, or the far side of the range or pattern that was broken; for a short, the mirror swing high. State it in `strategy.md` with the rest of the rules, and say why its break invalidates the trade. It is pre-registered: which pivot, over which window and on which timeframe. Each alternative definition is a trial.
- **`signals` returns it.** Next to `side`, a float column `invalidation`: on every row with a side, that level as a price; null where the side is 0. Where the side starts it must sit below the close for a long and above it for a short; on the rows that hold the side the price may cross it (the stop is the buffer beyond it), and the level is read again only if the engine re-enters after a stop or a target, which a crossed level skips. The backtest refuses a missing column, a level on the wrong side where the side starts and a level that reads the future (it is checked on truncated histories like the side).
- **The engine does the rest, the same way for every strategy.** The stop sits `buffer_atr` ATR beyond the level, the take-profit `reward_risk` times the actual fill-to-stop distance away (2R with `reward_risk: 2`), size follows from that distance, and break-even triggers at `trigger_r` R. If the next open has already gapped through the stop, the entry is skipped and counted. A strategy never sets the buffer or the target itself.
- **Pivots must be confirmed.** A swing low at bar p is known only once the bars that confirm it have closed (for a fractal of k bars on each side, at p + k). Never use a centered window (`rolling(..., center=True)`) or a pivot that the next bars could still erase; use the last confirmed pivot, or the lowest low of an explicit trailing window that ends at the decision bar.
- **Distance sanity.** A level a fraction of an ATR away makes a stop that noise hits and that costs dominate; a level many ATR away makes a target that a day trade will rarely reach before the time exit. Report the distribution of the stop distance in ATR (median and percentiles over the entries, counted before the first validation window) in `strategy.md`; do not filter entries by it after looking at results.
- **No re-entry by accident.** The engine re-enters at the next bar when a stop or a target closes a trade while `side` still asks for a position. Emulate the barriers in `signals` (with the same level, buffer, `reward_risk` and break-even as the profile) and go flat after them, as the existing strategies do with ATR barriers, unless re-entering is part of the rule.
- Results under structural stops are not comparable one to one with strategies that ran with ATR exits; `strategy-results.md` says which exits each strategy used.

## Do not repeat strategies

Before proposing anything, read every `experiments/*/strategy.md` of the workspace: the header, the description and the conclusions.
- A strategy is the same if its indicators, entry logic and exit logic match, whatever the parameter values. Changing a parameter or the asset is a re-test of the same strategy, not a new one, unless the user asks for it.
- A rejected strategy is not proposed again, and neither is one that only renames or reorders the same rules.
- Trials accumulate across runs. The Deflated Sharpe counts every backtest logged on the same symbol over an overlapping period, from earlier strategies and from the current ones (step 8).

## Loop

1. **Propose.** One hypothesis with an economic mechanism: who is on the other side and why the edge should exist. Draw indicator ideas from `references/murphy.md` (trend, moving averages, oscillators, volume, candles, patterns). Combine at most a few; every extra rule is a degree of freedom. Choose the timeframe stack (one or several, see the sections on timeframes) and decide whether another asset adds context (optional, see the section on cross-asset context). The X axis is built from the progressions of the section above, never from a level on a single bar: for each feature say over which window and time unit it is measured and why it carries more context than the static level it replaces.
2. **Find the reference.** Per the workspace rules, find the book's implementation for labels, walk-forward, backtest, costs and risk with the `ml4t-code-scout` agent, and cite the permalinks in `research.md`.
3. **Create the folder** `experiments/<descriptive_name>/` in the workspace. The name says what the strategy does, in `snake_case` (for example `vwap_pullback_volume_confirmation_1h`). It must not exist.
   ```
   experiments/<descriptive_name>/
   ├── strategy.md         description first, conclusions at the end of the run
   ├── strategy.py         the rules: `signals(bars)` returns the wanted side after each close
   ├── test_strategy.py    tests of the rules
   ├── setup.yaml, training/, features.py, research.md   the experiment of `experiment-design`
   └── run_log/            written by the engine
   ```
4. **Write `strategy.md` before any code** (template below).
5. **Make it an experiment.** Express the indicators as causal feature families in `features.py` (role `signal`), using the dynamic transformations above: deltas, cumulative changes, slopes, accelerations and sequence or regime counts over an explicit lookback. Pick the model menu with the `Models` section, starting from the linear baseline. Fill `setup.yaml`, `training/` and `research.md`. `trading-engine check-experiment` must pass. `trading-engine run` then gives the signal diagnostics (rank IC with HAC) of the indicators before any strategy outcome is looked at.
6. **Implement the rules** in `strategy.py`: `signals(bars)` receives the bars of the symbol (same columns as a feature family) and returns a DataFrame with the same number of rows and an integer column `side`: +1 long, -1 short, 0 flat, the position wanted after the close of each bar. With structural stops it also returns the float column `invalidation` (see Stops at the structural invalidation).
   - Causal, like a feature family: the backtest recomputes the signal on truncated histories and refuses one that reads the future (`LookAheadError`).
   - Only values allowed by `mapping.position_state_space` (`long_only`, `short_only`, `long_short`).
   - The strategy gives the direction and, with structural stops, the level that invalidates it (see Stops at the structural invalidation). Entry timing (next open), the stop buffer, the target as a multiple of the actual risk, size, costs and kill switches come from `setup.yaml` and `risk_profile.yaml`, and the backtest applies them the same way to every strategy. A strategy never loosens them. Run `trading-engine check-risk`, which prints the stop method in force.
   - Every filter in the rules is part of the strategy's signature and a degree of freedom.
   - The engine imports `strategy.py` by its path, without putting the experiment folder on `sys.path`, so `import features` fails. When the rules reuse the feature families, load the sibling file by path:
     ```python
     import importlib.util
     from pathlib import Path

     _spec = importlib.util.spec_from_file_location("<name>_features", Path(__file__).with_name("features.py"))
     features = importlib.util.module_from_spec(_spec)
     _spec.loader.exec_module(features)
     ```
7. **Test the rules** in `test_strategy.py`, loading `strategy.py` by path the same way: fixtures with known outcomes, and a look-ahead test (recompute on a truncated history and compare the past). Run them with `trading-engine test experiments/<name>`; they must pass.
8. **Backtest** with `trading-engine backtest experiments/<name>` (`{{command_prefix}}backtest`). It is the shared harness of the engine, so every strategy is simulated the same way and results compare:
   - Data in `[data_start, holdout start)`; the holdout is never read. Evaluated on the validation windows of the fold plan of the primary label. Parameters are fixed in `strategy.md` before looking at validation, or fitted on data before the first validation window (see Frozen parameters).
   - Fills at the open of the next bar that trades inside the session, stop and target fixed at entry (structural: `buffer_atr` ATR beyond the strategy's invalidation level, target at `reward_risk` R; ATR method: ATR multiples), stop first when both are touched, an entry whose open has gapped through the structural stop skipped and counted, fixed fractional sizing rounded down to the lot step (below the minimum lot the trade is skipped and counted), fees and slippage from `setup.yaml`, losing-streak pause and drawdown ladder from the risk profile.
   - It needs `costs.slippage_bps` (the estimated half spread, with `estimated_half_spread`) and the contract specification of the symbol in `risk_profile.yaml` (`account.symbols`). **Ask the user for the specification** (contract size, minimum lot, lot step, maximum lot, leverage if used); never assume it.
   - Reports the cost sweep and the break-even cost, the same signal at random timing with the same exits (the baseline for entries that carry no edge), holding the strategy's average net exposure (short when it was net short), and the Deflated Sharpe.
   - One symbol per experiment. Trailing stop and partial closes are not simulated: if the profile enables them the backtest refuses to run. Break-even is simulated: once price reaches the trigger in favour (`trigger_r` R with structural stops, `trigger_atr` ATR with ATR stops), the stop moves from the next bar to the cost-covering level (entry and exit fees plus slippage) plus `offset_atr` cushion. Results exclude funding and swap. Closed sessions and bars without trades fill nothing (see Markets that close).
   - Trials accumulate by themselves: every backtest logged in any experiment of the workspace on the same symbol and an overlapping period counts for the Deflated Sharpe, including discarded ones. Any change to `strategy.py` or `features.py` is a new trial.
9. **Judge** with the criterion below.
10. **Review.** The `bias-reviewer` agent reviews any strategy before it is called profitable; the `results-analyst` agent interprets the numbers.
11. **Document.** Complete the conclusions in `strategy.md` and set its status, also when it is rejected. Rejections are information for the next run. Then add the strategy to `strategy-results.md` (section below).
12. **Repeat or stop.** If it is not profitable, go back to step 1 with a different strategy. Stop at the first profitable one, or when the budget is spent: 8 strategies per run unless the user sets another number. Then refresh the conclusions of `strategy-results.md`, commit it together with the code of the strategies that qualify, as described below, and report honestly.

## Profitable means (on the validation windows, never the holdout)

All of these, together:
- Net return after fees and slippage is positive.
- At least 100 trades. With fewer, the result is noise.
- Positive in at least 60% of the folds, not only in the aggregate.
- Survives costs at twice the assumed level (break-even cost at least 2x).
- Deflated Sharpe probability of at least 0.95 with the accumulated trial count (`ml4t-diagnostic`).
- Maximum drawdown below the first level of the profile's drawdown ladder that stops new positions.
- Beats at least 95% of the draws of the same signal at random timing, with the same exits.

The backtest checks all of these and prints them. The numbers are defaults; the user may change them in `evaluation.criteria` of `setup.yaml` (`min_trades`, `min_positive_fold_share`, `min_cost_multiple`, `min_dsr`, `min_random_percentile`), and the strategy document records the ones used.

A profitable strategy is a candidate, not a conclusion. Offer the user the sealed holdout once, only if they ask, with the pipeline frozen.

## `strategy.md`

```markdown
---
status: proposed        # proposed | implemented | profitable | rejected | inconclusive
signature: <indicators + entry logic + exit logic, no parameter values>
style: <scalping | day trading | swing>
timeframe: <cadence>
assets: [<SYMBOL>]
volume: <real | ticks>
trials: <this strategy only: its backtests plus the model configurations tried in run>
---
# <descriptive name>

## Description
What it does, in plain words: the market behavior, the indicators and why.

## Timeframes
The entry timeframe (decision cadence) and, if there are more, each larger timeframe with its role (trend, setup, volume, momentum...), the analysis it carries and whether it reads the forming bar or the closed bars. Say that the ATR is measured on the entry timeframe. A single-timeframe strategy writes one line.

## Cross-asset context   <!-- optional: omit when the strategy reads one asset -->
The other asset or assets, the economic link, whether the correlation is used as a driver or as a regime signal, the window and the thresholds, and where the data comes from (stored, downloaded by the user or by the agent).

## Features (the X axis)
Each feature, its timeframe, its lookback window, its time unit, and why the progression it encodes carries more context than the static level it replaces.

## Rules
Entry, exit, filters, how volume confirms, parameters and their pre-registered values. With structural stops, the invalidation level (which pivot or range edge, on which timeframe) and why its break refutes the hypothesis, with the distribution of its distance in ATR.

## Data
Asset, market and its session, source, period, cadence, folds, and the period any frozen parameter was fitted on.

## Expected risks
How it fails (failure modes of the strategy map).

## Conclusions   <!-- written when the run ends -->
Metrics per fold, trades, costs, break-even cost, skipped signals, accumulated trials, Deflated Sharpe, comparison with the baselines, verdict and what was learned. Say that results exclude funding and swap, which spread was used, and whether volume was real or ticks.
```

## `strategy-results.md`

One consolidated document at the root of the workspace with the results of every strategy of every run. `strategy.md` keeps the detail of one strategy; this document is where they are compared. Every run of `{{command_prefix}}discover` leaves it up to date, also when no strategy is profitable. Template, column order and rules: `references/strategy-results-template.md`.

Structure: three numbered sections, then annexes.
1. **Resultados**: a single table with all the strategies, not split by round or run, with the extra column `Rentabilidad anual` (the net return projected to one year).
2. **Detalle de las estrategias**: one entry per strategy with the name as title, asset, timeframe and description of the rule.
3. **Conclusiones**: the verdict, the best strategies found (profitable and passing the tests, or with a positive net return but an inconclusive result), the reading of the best candidate and the cross-cutting findings.
- Annexes: evaluation setup and criteria, review of the strongest candidates, limitations, pending work.

Rules:
- Update the existing document: add rows, details and conclusions; do not regenerate it. If it does not exist, create it from the template.
- Figures come from the `run_log/` of each experiment and the backtest output, never from memory. Compute the annualized return with a script, as the template says.
- Never present a strategy that failed a criterion as profitable. When none passes all of them, say so in the first lines and in section 3.

**Commit.** Commit this document, and the code of the strategies that qualify (below), on the branch `strategy-results` of the plugin repository: the document as `docs/strategy-results.md`, each strategy under `docs/strategies/<name>/`. Nothing else goes in this commit. Never on `main` or on the branch that is checked out. Do it once, when the run ends.

A strategy qualifies for its code to be documented when its `status` is `profitable` (it passed every criterion), or `inconclusive` with a positive net return. Rejected strategies do not qualify, even with a positive net, and neither does an inconclusive one with a zero or negative net. For each one that qualifies and is not on the branch yet, copy these files of its experiment folder: `features.py`, `strategy.py`, `test_strategy.py`, `setup.yaml`, `research.md`, `strategy.md` and `training/*.yaml`. Never copy `run_log/` (it holds the registry and predictions), `__pycache__/` or any data. Take the files as they are when the run ends, with the conclusions of `strategy.md` written and any frozen parameters (a fitted filter or model) inside `features.py`, so that the strategy can be reproduced. A strategy already on the branch is copied again only if its status or conclusions changed, and the commit message says so.

Steps:
1. `git -C "{{plugin_root}}" rev-parse --is-inside-work-tree` must succeed and the repository must be the plugin's own checkout. If it is not (an installed copy of the plugin, for example), do not initialize a repository or commit anywhere else: tell the user that the document was updated but not committed, and why.
2. Check out the branch in a temporary worktree outside the repository so the working tree and the current branch stay as they are: `git -C "{{plugin_root}}" worktree add <temp dir> strategy-results`. If the branch only exists on the remote, use `-b strategy-results origin/strategy-results`; if it exists nowhere, create it as an orphan branch with `git -C "{{plugin_root}}" worktree add --orphan -b strategy-results <temp dir>`. The branch holds only `docs/`: it never contains a copy of the plugin, so it does not go stale when `main` changes.
3. Copy `strategy-results.md` to `<temp dir>/docs/strategy-results.md` and the qualifying strategies to `<temp dir>/docs/strategies/<name>/`, `git add` those paths alone and commit. The message is one imperative line that says what changed (`Add strategies 21 to 24 and the code of the inconclusive ones`), and names any earlier figure that was corrected. The document and the code may go in two commits if that reads better.
4. Remove the worktree with `git -C "{{plugin_root}}" worktree remove <temp dir>`.
5. Do not push. Say the commit hash and ask the user whether to push `strategy-results`.

## Never

- Select or tune on the holdout, or look at it before the user asks.
- Count only the winning strategy: every strategy and every config is a trial.
- Report a result without costs, without its period and without its trial count.
- Invent numbers or data. If a step fails, report it.
- Give financial advice. The output is research.
