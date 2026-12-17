---
name: risk-management
description: The user's personal risk management, aligned with Machine Learning for Trading (ch17, ch19) - fixed fractional sizing at 1% of equity per trade with 3% total open risk and a 25% concentration cap, a losing-streak pause plus a graduated drawdown kill switch, a stop-loss at the structural invalidation level plus a buffer (or at an ATR multiple) with the take-profit at a fixed multiple of the actual risk, trailing stop, break-even and partial closes with reward/risk between 1.5 and 3, and a simulated account that does not depend on any broker or platform. Use when designing or reviewing sizing, exits or portfolio limits, when simulating trades, when editing risk_profile.yaml, or whenever a proposal involves position size, stops or targets.
---
# Personal risk management

{{#claude}}
Risk tolerance is personal, so the rules live in the workspace's `risk_profile.yaml` (template: `{{plugin_root}}/templates/workspace/risk_profile.yaml`), validated with `trading-engine check-risk`. **The book wins**: where a personal rule and Machine Learning for Trading differ, the profile follows the book, and the table below records why. Never loosen a value under `limits` or `kill_switch` on your own; only the user changes them.
{{/claude}}
{{#opencode}}
Risk tolerance is personal, so the rules live in the workspace's `risk_profile.yaml` (template: `{{plugin_root}}/templates/workspace/risk_profile.yaml`, where `trading-engine root` prints the plugin root), validated with `trading-engine check-risk`. **The book wins**: where a personal rule and Machine Learning for Trading differ, the profile follows the book, and the table below records why. Never loosen a value under `limits` or `kill_switch` on your own; only the user changes them.
{{/opencode}}

## Rules and their source

| Rule | Profile | Book source | Decision |
|---|---|---|---|
| Risk per trade ≤ 1% | `limits.max_risk_per_trade_pct` | `19_risk_management/03_position_sizing_mae_mfe.py`, fixed fractional sizing (`risk_per_trade = 0.01`) | Kept. The base is **equity** (the book's portfolio value V), not free margin: free margin shrinks with open positions and depends on the broker's margin model. |
| Size from the stop | `size = equity × risk / stop distance` | Same notebook: shares = V·r / \|entry − stop\|, integer floor | Size is rounded **down** to the lot step; below the minimum lot the trade is skipped, never rounded up. Fees and slippage at the stop count as risk. |
| Concentration cap | `limits.max_position_pct: 25` | Same notebook, `max_position_pct = 0.25` | **Added.** Tight stops in calm markets would otherwise produce oversized notional. When the cap binds, the trade risks less than 1%. |
| Total open risk ≤ 3% | `limits.max_total_risk_pct` | ch19 control matrix (concentration, leverage limits) | User rule, consistent with the book. Open risk is measured to each position's current stop; a new trade opens only if it fits. |
| 3 losses → 2 h pause | `kill_switch.consecutive_losses` | ch19: every trigger needs metric, threshold, action, escalation and reinstatement | Kept as a behavior trigger across the whole portfolio, with explicit reinstatement (entries resume when the pause ends; the counter resets). |
| Drawdown kill switch | `kill_switch.drawdown_ladder` | ch19 Table 19.7 (5/10/15/20/30% drawdown); "graduated escalation instead of a single binary cutoff"; `ml4t.backtest.risk.MaxDrawdownLimit` | **Added.** The losing-streak pause alone is a single binary cutoff; the ladder is the escalation path. Levels clear when drawdown recovers below the previous threshold; unwind and terminate need the user's review. |
| SL, TP, trailing, break-even, partial closes | `trade_management` | `19_risk_management/02_exit_strategies.py`, `03` (scale-out), `11_systematic_risk_sweep.py` | Kept, configurable. Values are **pre-registered priors**, calibrated only on a calibration window with MAE/MFE and frozen before evaluation. Each configuration compared is a trial. |
| Structural stop | `stop_loss.method: structural`, `buffer_atr`; `take_profit.reward_risk` | `03_position_sizing_mae_mfe.py` sizes from \|entry − stop\| whatever places the stop; ch19: a stop should sit where the trade thesis is wrong | **User rule.** The stop sits beyond the level that invalidates the hypothesis (below the relevant swing low for a long, above the swing high for a short) plus a buffer of `buffer_atr` ATR, so crossing it means the structure behind the trade is broken. The take-profit is `reward_risk` times the actual entry-to-stop distance (R), never an arbitrary volatility multiple. The strategy defines the level, causally, in its `invalidation` column; the buffer is the profile's, the same for every strategy. |
| ATR stop | `stop_loss.method: atr` | The book's `ATRStopConfig` (stop 2 ATR, target 3 ATR) | Available for experiments that pre-register it. With it the target is `take_profit.atr_multiple` ATR. |
| RR between 1.5 and 3 | `limits.reward_risk` | The book's ATR prior gives 1.5 | Kept as an ex-ante bound on the calibration search; `take_profit.reward_risk` must sit inside it. |
| Distances never in price units | `volatility` | `02_exit_strategies.py` takeaway 3: ATR-scaled distances are portable across assets and periods | Kept. The buffer, the ATR stop and the break-even cushion are ATR multiples; the structural level is a price the strategy derives from the market itself. ATR is taken **at entry** from the last closed bar and fixed for the trade (the book lists using current ATR as a limitation). |
| Same-bar stop and target | simulation contract | `02_exit_strategies.py` takeaway 4 | The stop settles first. Assuming the target first manufactures winners. |

## Simulated account

The template simulates a 10,000 USC account (= 100 USD). It is not tied to any broker or platform: `broker`, `type` and `platform` are optional labels. Leverage, margin call and stop-out are `null`, and `account.symbols` is empty, until the user provides them for each symbol an experiment simulates. `check-risk` warns while they are missing.

**Ask the user first how to fill them.** Do not assume a platform. The usual ways are the contract specification of the user's own platform or broker, values the user types in, or assumptions the user declares explicitly. Record which one was used, and say so in every result that depends on assumed values. Never fill them from memory or third-party pages, and never choose the assumptions for the user.

Consequences of a 100 USD account:
- 1% risk is 1 USD (100 USC) per trade. With the minimum lot, many stop distances will require more risk than that; those trades are **skipped**, and the share of skipped signals must be reported, because it changes the strategy.
- Costs are the broker's: spread (and swaps when holding past rollover), not the research venue's fees.

## Research data versus execution venue

Signals are researched on the data source declared for each asset. It must have real traded volume: volume is what shows the conviction behind a price move, so a move on heavy volume and the same move on thin volume are not the same signal.

Tick volume (`volume_ticks`, see the `data-schema` skill) is the only alternative, and only when no source can provide real volume and the user explicitly authorizes it. Never switch to it on your own. It counts trades, not the quantity traded, so it does not measure conviction the same way and can distort the results. Any result that rests on it says so.

When execution is simulated on a different venue, such as a CFD broker, which quotes its own prices and has no exchange volume, treat it explicitly:
- The research venue's price is a proxy for the execution venue's price; the gap between them is a cost and a risk, not zero.
- The spread model must come from the execution venue's own quotes (for example, recorded from its platform), not from the research venue.
- Any result says which venue its costs assume.

## Evaluation protocol for the rules (ch16, ch19)

- Calibrate exit rules on the calibration window only, freeze them, then evaluate once (`11_systematic_risk_sweep.py`: "calibrate before evaluating").
- Test exit rules on entries that carry no edge too: a signal's timing can flatter or damn a rule (`02_exit_strategies.py` takeaway 2).
- Combining rules inherits the tightest one: adding an overlay only shortens trades (takeaway 6).
- Labels must match exits (ch07): with stops and targets, use triple-barrier labels with the same barriers and a time limit.
- A structural level is part of the strategy: which swing it reads, over which window and on which timeframe is pre-registered in `strategy.md` like any other rule, and each alternative definition is a trial. It must be a level whose break really contradicts the trade (the swing low that the move started from, the far side of a range that was broken), not one chosen to make the stop tight. A stop that sits a fraction of an ATR from the entry is noise, and costs weigh more on it.
- Changing an overlay is a mechanic change: bump `setup_version` and rebuild the baseline.
- Stops, trailing, break-even, partial closes and both kill switches are path-dependent, so they are simulated bar by bar. `trading-engine backtest` simulates the stop, the take-profit, break-even, the sizing, the losing-streak pause and the drawdown ladder; trailing stop and partial closes are not simulated yet, and the backtest refuses to run when the profile enables them. Break-even triggers once price reaches the trigger in favour from entry (`trigger_r` R with structural stops, `trigger_atr` ATR with ATR stops) and moves the stop, from the next bar, to the smallest raw level that covers the entry fee, the exit taker fee and slippage (plus `offset_atr` ATR of cushion). The engine's fills are checked against `ml4t-backtest` in the tests (`StopLoss`, `TrailingStop`, `ScaledExit` and `MaxDrawdownLimit` there are the reference for the missing ones).
- The pause is clock time: two bars at a 1h cadence, less than one bar at 4h. Say so when it happens.
- Same profile in backtest, paper and any future live system (ch25).

## Scope

Research and simulation only. Nothing in this plugin places real orders.
