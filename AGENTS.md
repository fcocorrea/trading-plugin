# trading-plugin (OpenCode)

This repository is the plugin, not a research workspace. Do not create `data/`,
`experiments/` or `risk_profile.yaml` here: they belong to a separate workspace
(see `templates/workspace/`).

## Layout

- `.opencode/commands/trading/` — one file per `/trading/<name>` command.
- `.opencode/agents/` — subagents (`mode: subagent`, read-only except for `ml4t-ref` in `ml4t-code-scout`).
- `.opencode/skills/<id>/SKILL.md` — knowledge the agent loads on demand.
- `.opencode/plugins/trading/` — puts `bin/` on the shell PATH, exports
  `TRADING_PLUGIN_ROOT` and denies shell commands that target order endpoints.
  Loaded automatically; no config entry is needed.
- `engine/` — Python package. Run it through `bin/trading-engine`; it sets
  `TRADING_PLUGIN_ROOT` and `PYTHONPATH`.
- `bin/` — bash launchers (`trading-engine`, `ml4t-ref`) plus their `.cmd` shims for
  Windows, which find a bash interpreter through `_bash-path.cmd`.
- `scripts/install.ps1`, `scripts/install.sh` — copy the definitions into the global
  OpenCode config so `/trading/*` works outside this repository.

## Rules

- Research and simulation only. Never add code that sends orders.
- Paths inside commands and skills use `$TRADING_PLUGIN_ROOT`; the engine accepts
  both that variable and the legacy `CLAUDE_PLUGIN_ROOT`, but new code uses
  `TRADING_PLUGIN_ROOT` only.
- The `bin/` launchers stay LF-only; the `.cmd` shims are CRLF through `.gitattributes`.
- Tests: `cd engine && python -m pytest -q`.
