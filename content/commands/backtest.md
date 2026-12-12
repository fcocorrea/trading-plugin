---
description: Backtest an experiment's rule-based strategy over its validation windows, with costs, the risk profile, baselines and the Deflated Sharpe
{{#claude}}
argument-hint: <experiment folder> [--rerun] [--draws N]
allowed-tools: Bash(trading-engine:*)
{{/claude}}
---
Arguments: $ARGUMENTS

1. Run `trading-engine check-experiment "<path>"` and `trading-engine check-risk`. If either fails, stop.
2. If `check-risk` warns that broker conditions are missing, or the backtest stops because `account.symbols.<SYMBOL>` lacks the contract specification, ask the user for those values (contract size, minimum lot, lot step, maximum lot, and leverage if they use it). Never assume them or fill them from memory.
3. Run `trading-engine backtest "<path>"` with the options the user asked for. Identical backtests are reused from `run_log/`; `--rerun` simulates again. The Deflated Sharpe always uses the trials logged at that moment.
4. Report the output as is, then interpret it with the `results-analyst` rules (see `trading-metrics`):
   - It is a strategy outcome on validation windows only. Say how many trials the Deflated Sharpe counts, across every experiment of the workspace on that symbol and period.
   - Say which checks fail, and what the break-even cost and the random-entry baseline mean for the result.
   - Say what it does not model: funding, spread (estimated), and any warning printed.
5. If it stops with a `LookAheadError`, explain which rule reads the future and how to make it causal. Never bypass the check.

Never evaluate the sealed holdout. The backtest does not read it.