---
description: List data sources, their status and their capabilities
{{#claude}}
allowed-tools: Bash(trading-engine:*)
{{/claude}}
---
Run `trading-engine sources` and show the table as is.

Explain in one sentence what `not_implemented` means when it appears, and why a source without a valid `volume_unit` does not meet the volume requirement. If a source shows `ticks`, say that it is a tick count, not real volume: it only meets `volume_ticks`, and the results can be distorted by it. Do not suggest paid sources without asking the user.