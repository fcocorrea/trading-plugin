---
description: List market profiles and their implementation status
{{#claude}}
allowed-tools: Bash(trading-engine:*)
{{/claude}}
---
Run `trading-engine markets` and show the table.

If the user wants to work on a market whose status is not `implemented`, explain that the engine refuses to run it and that its adapter and rules must be written first (see the market-profiles skill).