import { existsSync, readFileSync } from "node:fs"
import { delimiter, dirname, join, resolve } from "node:path"
import { fileURLToPath } from "node:url"
import { Plugin } from "@opencode/plugin"

/**
 * Puts the plugin's launchers on the shell PATH, exports TRADING_PLUGIN_ROOT, and
 * refuses shell commands that target exchange order endpoints.
 *
 * It is a guard against accidents, not a security boundary: anyone with shell access
 * can get around it. The real protection is having no trading credentials.
 */

const ORDER_ENDPOINT =
  /(fapi|api)\/v[0-9]+\/(order|batchOrders|leverage|marginType|positionSide)|(new_?order|place_?order|create_?order)/i

const HERE = dirname(fileURLToPath(import.meta.url))

function isPluginRoot(directory: string | undefined): directory is string {
  if (!directory) return false
  return (
    existsSync(join(directory, "bin", "trading-engine")) &&
    existsSync(join(directory, "engine", "pyproject.toml"))
  )
}

/**
 * The plugin lives inside the repository (`.opencode/plugins/trading`) or, after
 * `scripts/install.*`, in the OpenCode config directory, where `root.txt` records
 * the repository it was installed from.
 */
function pluginRoot(): string | undefined {
  const installed = join(HERE, "root.txt")
  const candidates = [
    process.env.TRADING_PLUGIN_ROOT,
    resolve(HERE, "..", "..", ".."),
    existsSync(installed) ? readFileSync(installed, "utf8").trim() : undefined,
  ]
  return candidates.find(isPluginRoot)
}

function prependPath(current: string | undefined, entry: string): string {
  const parts = (current ?? "").split(delimiter).filter(Boolean)
  return [entry, ...parts.filter((part) => part !== entry)].join(delimiter)
}

export default Plugin.define({
  id: "trading",
  async setup(ctx) {
    const root = pluginRoot()
    if (!root) {
      console.error(
        "trading plugin: repository root not found. Expected bin/trading-engine and engine/pyproject.toml " +
          "three levels above the plugin or in root.txt next to index.ts.",
      )
      return
    }

    const bin = join(root, "bin")

    await ctx.shell.hook("create.before", (event) => {
      const pathKey = Object.keys(event.env).find((key) => key.toUpperCase() === "PATH") ?? "PATH"
      event.env[pathKey] = prependPath(event.env[pathKey] ?? process.env[pathKey], bin)
      event.env.TRADING_PLUGIN_ROOT = root
      if (process.env.TRADING_PYTHON) event.env.TRADING_PYTHON = process.env.TRADING_PYTHON
    })

    await ctx.permission.hook("evaluate", (event) => {
      if (event.action !== "shell") return
      if (!event.resources.some((resource) => ORDER_ENDPOINT.test(resource))) return
      event.effect = "deny"
      event.message =
        "Blocked: this project does not send orders to exchanges. Public data and simulation only."
    })
  },
})
