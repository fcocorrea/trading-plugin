# Installs the trading plugin into the global OpenCode configuration, so the
# /trading/* commands, the subagents, the skills and the plugin are available in
# every workspace (not only in this repository).
#
#   ./scripts/install.ps1                  # -> $HOME\.config\opencode
#   ./scripts/install.ps1 -ConfigDir D:\cfg # explicit destination
#
# Re-run it after changing commands, agents, skills or the plugin: the script
# replaces what it installed before.
param(
  [string]$ConfigDir = $(if ($env:OPENCODE_CONFIG_DIR) { $env:OPENCODE_CONFIG_DIR } else { Join-Path $HOME ".config\opencode" })
)

$ErrorActionPreference = "Stop"

$Root = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$Source = Join-Path $Root ".opencode"

function Sync-Folder([string]$From, [string]$To) {
  if (Test-Path $To) { Remove-Item $To -Recurse -Force }
  New-Item -ItemType Directory -Force (Split-Path $To -Parent) | Out-Null
  Copy-Item $From $To -Recurse -Force
}

if (-not (Test-Path (Join-Path $Source "plugins\trading\index.ts"))) {
  throw "This script must live in <plugin>\scripts\; $Source does not look like the plugin tree."
}

New-Item -ItemType Directory -Force $ConfigDir | Out-Null

Sync-Folder (Join-Path $Source "commands\trading") (Join-Path $ConfigDir "commands\trading")
New-Item -ItemType Directory -Force (Join-Path $ConfigDir "agents") | Out-Null
foreach ($agent in Get-ChildItem (Join-Path $Source "agents") -Filter *.md) {
  Copy-Item $agent.FullName (Join-Path $ConfigDir "agents\$($agent.Name)") -Force
}
foreach ($skill in Get-ChildItem (Join-Path $Source "skills") -Directory) {
  Sync-Folder $skill.FullName (Join-Path $ConfigDir "skills\$($skill.Name)")
}
Sync-Folder (Join-Path $Source "plugins\trading") (Join-Path $ConfigDir "plugins\trading")

# The plugin resolves bin/, engine/ and templates/ from the repository; when it is
# installed outside the repository, root.txt records where they are.
[IO.File]::WriteAllText((Join-Path $ConfigDir "plugins\trading\root.txt"), $Root, (New-Object System.Text.UTF8Encoding($false)))

Write-Host "Installed into $ConfigDir"
Write-Host "  commands\trading\  $((Get-ChildItem (Join-Path $Source 'commands\trading') -Filter *.md).Count) commands"
Write-Host "  agents\            $((Get-ChildItem (Join-Path $Source 'agents') -Filter *.md).Count) agents"
Write-Host "  skills\            $((Get-ChildItem (Join-Path $Source 'skills') -Directory).Count) skills"
Write-Host "  plugins\trading\   plugin root: $Root"
Write-Host ""
Write-Host "Python environment: run /trading/setup once, or: python -m venv `"$Root\engine\.venv`""
