# trading-research-framework

This repository is the framework, not a research workspace. It is loaded by
Claude Code and OpenCode as the `trading` plugin. Do not create `data/`,
`experiments/` or `risk_profile.yaml` here: they belong to a separate workspace
(see `templates/workspace/`).

The framework ships the same research structure to Claude Code and OpenCode. The
content is written once and rendered into each harness's layout.

## Source of truth

`content/` is the only place to edit skills, agents, commands and the workspace
instructions:

- `content/skills/<id>/...`
- `content/agents/<name>.md`
- `content/commands/<name>.md`
- `content/workspace/instructions.md`

`scripts/render.py` (standard library only) generates both layouts:

| | Claude Code | OpenCode |
|---|---|---|
| Skills | `skills/` | `.opencode/skills/` |
| Agents | `agents/` | `.opencode/agents/` |
| Commands | `commands/` (`/trading:<name>`) | `.opencode/commands/trading/` (`/trading/<name>`) |
| Workspace template | `templates/workspace/CLAUDE.md` | `templates/workspace/AGENTS.md` |

Generated paths are overwritten on every render and `--check` fails while they
differ; never edit them directly. The template language is line based:

- `{{plugin_root}}` — `${CLAUDE_PLUGIN_ROOT}` or `<plugin root>`.
- `{{command_prefix}}` — `/trading:` or `/trading/`.
- `{{#claude}} ... {{/claude}}`, `{{#opencode}} ... {{/opencode}}` — blocks kept
  only for that harness (frontmatter fields, permissions, harness-specific
  paragraphs).

## Layout

- `.opencode/plugins/trading/` — puts `bin/` on the shell PATH, exports
  `TRADING_PLUGIN_ROOT` and denies shell commands that target order endpoints.
  Loaded automatically; no config entry is needed.
- `.claude-plugin/plugin.json` and `hooks/` — the Claude Code equivalent: manifest
  and the order-endpoint guard.
- `engine/` — Python package. Run it through `bin/trading-engine`; it sets
  `TRADING_PLUGIN_ROOT` and `PYTHONPATH`.
- `bin/` — bash launchers (`trading-engine`, `ml4t-ref`) plus their `.cmd` shims
  for Windows, which find a bash interpreter through `_bash-path.cmd`.
- `scripts/install.ps1`, `scripts/install.sh` — copy the generated OpenCode
  layout into the global OpenCode config so `/trading/*` works outside this
  repository.

## Rules

- Research and simulation only. Never add code that sends orders.
- Change `content/`, then run `python scripts/render.py`; commit the source and
  the rendered files together. `python scripts/render.py --check` must pass.
- Paths inside commands and skills use `{{plugin_root}}`; the engine accepts both
  `TRADING_PLUGIN_ROOT` and the legacy `CLAUDE_PLUGIN_ROOT`, but the variable
  exposed to skills is `TRADING_PLUGIN_ROOT`.
- The `bin/` launchers stay LF-only; the `.cmd` shims are CRLF through
  `.gitattributes`.
- Tests: `cd engine && python -m pytest -q`.
