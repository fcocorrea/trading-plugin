#!/usr/bin/env bash
# Installs the trading plugin into the global OpenCode configuration, so the
# /trading/* commands, the subagents, the skills and the plugin are available in
# every workspace (not only in this repository).
#
#   ./scripts/install.sh                    # -> ${XDG_CONFIG_HOME:-$HOME/.config}/opencode
#   ./scripts/install.sh /path/to/config    # explicit destination
#
# Re-run it after changing commands, agents, skills or the plugin: the script
# replaces what it installed before.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source_dir="$root/.opencode"
config_dir="${1:-${OPENCODE_CONFIG_DIR:-${XDG_CONFIG_HOME:-$HOME/.config}/opencode}}"

[ -f "$source_dir/plugins/trading/index.ts" ] || {
  echo "install: ${source_dir} does not look like the plugin tree (.opencode/plugins/trading/index.ts is missing)" >&2
  exit 1
}

sync_folder() {
  rm -rf "$2"
  mkdir -p "$(dirname "$2")"
  cp -R "$1" "$2"
}

mkdir -p "$config_dir"

sync_folder "$source_dir/commands/trading" "$config_dir/commands/trading"
for agent in "$source_dir"/agents/*.md; do
  mkdir -p "$config_dir/agents"
  cp "$agent" "$config_dir/agents/"
done
for skill in "$source_dir"/skills/*/; do
  sync_folder "${skill%/}" "$config_dir/skills/$(basename "$skill")"
done
sync_folder "$source_dir/plugins/trading" "$config_dir/plugins/trading"

# The plugin resolves bin/, engine/ and templates/ from the repository; when it is
# installed outside the repository, root.txt records where they are.
printf '%s' "$root" > "$config_dir/plugins/trading/root.txt"

echo "Installed into $config_dir"
echo "  commands/trading/  $(find "$config_dir/commands/trading" -name '*.md' | wc -l | tr -d ' ') commands"
echo "  agents/            $(find "$config_dir/agents" -name '*.md' | wc -l | tr -d ' ') agents"
echo "  skills/            $(find "$config_dir/skills" -mindepth 1 -maxdepth 1 -type d | wc -l | tr -d ' ') skills"
echo "  plugins/trading/   plugin root: $root"
echo
echo "Python environment: run /trading/setup once, or: python -m venv \"$root/engine/.venv\""
