---
description: Discover a profitable trading strategy end to end - propose it, implement it, test it and backtest it inside a versioned setup, repeating within a fixed budget
{{#claude}}
argument-hint: [SYMBOL] [style] [cadence] [budget]
allowed-tools: Bash(trading-engine:*), Bash(ml4t-ref status), Bash(ml4t-ref path), Bash(ml4t-ref url:*)
{{/claude}}
---
Arguments: $ARGUMENTS

Follow the `strategy-discovery` skill end to end. The arguments are preferences, not requirements: whatever is missing (asset, style, cadence, budget), choose or propose as the skill says and state the choice and why.

1. Work in the workspace: the folder `TRADING_LAB_HOME` names or, when it is unset, the current directory (`trading-engine root` prints the plugin, not the workspace; never create experiments there). Read `risk_profile.yaml` and every `experiments/*/strategy.md` before proposing anything, so no strategy is repeated.
2. Take the asset from the arguments; otherwise pick one already declared (`trading-engine assets`), else propose one on an `implemented` market and declare it with `{{command_prefix}}add-asset`. Check the stored data with `trading-engine check-data <SYMBOL>` (add `--stream bars_1m` for a minute store) and fetch only what is missing from a free implemented source, one day first.
3. For each strategy, follow the skill's loop: hypothesis with an economic mechanism, `strategy.md` written before any code, the reference implementation of the book cited in `research.md`, the full experiment (`setup.yaml`, `training/`, `features.py`), causal features built on progressions with an explicit lookback, the rules in `strategy.py`, their tests (`trading-engine test experiments/<name>`), then `trading-engine check-experiment`, `check-risk` and `trading-engine backtest`. Use `{{command_prefix}}new-experiment` and `{{command_prefix}}backtest` for those steps instead of duplicating them.
4. Ask the user for the contract specification of the symbol (contract size, minimum lot, lot step, maximum lot, leverage if used) when the risk profile lacks it. Never assume it or fill it from memory.
5. Judge only with the skill's profitability criteria on the validation windows, cut the number of trials honestly and have `bias-reviewer` review the candidate and `results-analyst` interpret the numbers before calling anything profitable.
6. Repeat with a different strategy while the result is not profitable and the budget is not spent (8 strategies unless the user sets another number), then report the outcome as is, including "no profitable strategy found".
7. Document every strategy, rejected ones included, in `strategy-results.md` at the workspace root as the skill's `strategy-results.md` section and `references/strategy-results-template.md` say. When the run ends, commit that file, together with the code of the strategies that are `profitable` or `inconclusive` with a positive net return, on the `strategy-results` branch of the plugin repository and ask before pushing.

Never read the sealed holdout. Offer it once, only if the user asks and the pipeline is frozen.
