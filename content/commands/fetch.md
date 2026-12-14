---
description: Download, validate and store an asset's data for a date range
{{#claude}}
argument-hint: <SYMBOL> <YYYY-MM-DD> <YYYY-MM-DD> [trades|quotes|bars_1m]
allowed-tools: Bash(trading-engine:*)
{{/claude}}
---
Arguments: $ARGUMENTS

Run `trading-engine fetch <SYMBOL> --start <start> --end <end> --stream <stream>`. The default stream is `trades`. Both dates are included in the download.

Stream `bars_1m` stores one-minute bars (open, high, low, close, volume, notional, buy and sell volume and the tick count `n_trades` of each bar) instead of the trades. The day is downloaded and validated like a day of trades, aggregated, and the downloaded file is deleted unless `--keep-raw` is given. It takes a few KB per day instead of tens of MB, and experiments at any cadence that is a whole number of minutes read it the same way; use it to explore or to cover long periods, and `trades` only when a design needs the individual trades.

Rules:
- Before downloading, confirm the asset, the source and the range with the user, unless they already gave them explicitly.
- If the command fails with `MissingCapabilityError` or `UnimplementedError`, explain the reason as is. Do not try to bypass the validation or change the catalog to make it pass.
- When done, summarize successful, cached and failed days, and show the relevant warnings (trade_id gaps).