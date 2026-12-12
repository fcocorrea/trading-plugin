---
description: Show and validate the personal risk profile (risk per trade, circuit breaker, ATR-based trade management)
{{#claude}}
argument-hint: [path to risk_profile.yaml]
allowed-tools: Bash(trading-engine:*)
{{/claude}}
---
Arguments: $ARGUMENTS

{{#claude}}
1. If the workspace has no `risk_profile.yaml`, offer to copy `{{plugin_root}}/templates/workspace/risk_profile.yaml` to the workspace root, then walk through it with the user.
{{/claude}}
{{#opencode}}
1. If the workspace has no `risk_profile.yaml`, offer to copy `{{plugin_root}}/templates/workspace/risk_profile.yaml` to the workspace root (`trading-engine root` prints the plugin root), then walk through it with the user.
{{/opencode}}
2. Run `trading-engine check-risk` (with the path if one was given) and show the summary. If it warns that broker conditions are not confirmed, ask the user how they want to fill them (their platform's contract specification, their broker, or assumptions they declare); do not assume a platform.
3. If it fails, explain which personal rule is broken and propose the fix (see the `risk-management` skill). Never loosen a value in `limits` on your own: those are the user's personal rules, and only the user changes them.
4. If the user changes the profile after experiments exist, remind them that changing an overlay is a mechanic change: affected experiments need a new `setup_version` and a new baseline.