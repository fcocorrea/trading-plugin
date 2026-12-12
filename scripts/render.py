#!/usr/bin/env python3
"""Render the harness-specific layouts from content/.

The plugin ships the same research structure to two harnesses. Their folder
conventions differ, so every skill, agent, command and workspace instruction is
written once in content/ and rendered here:

    claude    -> skills/, agents/, commands/, templates/workspace/CLAUDE.md
    opencode  -> .opencode/skills/, .opencode/agents/,
                 .opencode/commands/trading/, templates/workspace/AGENTS.md

content/ is the only place to edit those files. Never edit the rendered copies:
they are overwritten, and `--check` fails while they differ.

Template syntax, line based:

    {{plugin_root}}         the plugin folder as each harness spells it
    {{command_prefix}}      /trading: (Claude) or /trading/ (OpenCode)
    {{#claude}} ... {{/claude}}       keep the block only for Claude
    {{#opencode}} ... {{/opencode}}   keep the block only for OpenCode

Usage:

    python scripts/render.py            # write both layouts
    python scripts/render.py --check    # verify the tree matches content/, exit 1 on drift

Only the Python standard library is used, so it runs with the system interpreter.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"

HARNESSES = {
    "claude": {
        "plugin_root": "${CLAUDE_PLUGIN_ROOT}",
        "command_prefix": "/trading:",
    },
    "opencode": {
        "plugin_root": "<plugin root>",
        "command_prefix": "/trading/",
    },
}

# Directories each harness owns. Files there that content/ does not produce are
# stale and are removed on render (and reported by --check). Directories that
# hold hand-written files (the OpenCode plugin, bin/, engine/) are never touched.
OWNED = {
    "claude": [Path("skills"), Path("agents"), Path("commands")],
    "opencode": [
        Path(".opencode/skills"),
        Path(".opencode/agents"),
        Path(".opencode/commands/trading"),
    ],
}
OWNED_FILES = {
    "claude": [Path("templates/workspace/CLAUDE.md")],
    "opencode": [Path("templates/workspace/AGENTS.md")],
}

OPEN = re.compile(r"^\{\{#(claude|opencode)\}\}$")
CLOSE = re.compile(r"^\{\{/(claude|opencode)\}\}$")
VAR = re.compile(r"\{\{(\w+)\}\}")


class RenderError(Exception):
    pass


def render_text(text: str, harness: str) -> str:
    """Apply conditionals and variables for one harness, line by line."""
    values = HARNESSES[harness]

    def substitute(match: re.Match[str]) -> str:
        key = match.group(1)
        if key not in values:
            raise RenderError(
                f"unknown placeholder {{{{{key}}}}}; known: {', '.join(sorted(values))}"
            )
        return values[key]

    out: list[str] = []
    stack: list[tuple[str, bool]] = []  # (harness named by the block, is it ours)
    for number, line in enumerate(text.splitlines(), start=1):
        opened = OPEN.match(line)
        if opened:
            stack.append((opened.group(1), opened.group(1) == harness))
            continue
        closed = CLOSE.match(line)
        if closed:
            if not stack or stack[-1][0] != closed.group(1):
                raise RenderError(f"line {number}: unexpected {line}")
            stack.pop()
            continue
        if not all(keep for _, keep in stack):
            continue
        try:
            out.append(VAR.sub(substitute, line))
        except RenderError as error:
            raise RenderError(f"line {number}: {error}") from None
    if stack:
        raise RenderError(f"unclosed block for {stack[-1][0]}")
    return "\n".join(out) + "\n"


def read_text(path: Path) -> str:
    # Read and write as bytes-decoded text with LF endings; the repository is
    # LF-only (.gitattributes), and git would otherwise rewrite the file for us.
    with open(path, encoding="utf-8", newline="") as handle:
        return handle.read().replace("\r\n", "\n")


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)


def content_sources() -> list[Path]:
    if not CONTENT.is_dir():
        raise RenderError(f"{CONTENT} does not exist")
    files = sorted(p for p in CONTENT.rglob("*") if p.is_file())
    if not files:
        raise RenderError(f"{CONTENT} is empty")
    return files


def target_for(source: Path, harness: str) -> Path:
    """Map one file under content/ to its path in a harness layout."""
    relative = source.relative_to(CONTENT)
    parts = relative.parts
    head = parts[0]
    if head == "skills":
        base = Path("skills") if harness == "claude" else Path(".opencode/skills")
    elif head == "agents":
        base = Path("agents") if harness == "claude" else Path(".opencode/agents")
    elif head == "commands":
        base = (
            Path("commands")
            if harness == "claude"
            else Path(".opencode/commands/trading")
        )
    elif head == "workspace" and relative.as_posix() == "workspace/instructions.md":
        return Path(
            "templates/workspace/CLAUDE.md"
            if harness == "claude"
            else "templates/workspace/AGENTS.md"
        )
    else:
        raise RenderError(
            f"{relative.as_posix()}: content/ only holds skills/, agents/, commands/ "
            "and workspace/instructions.md"
        )
    return base.joinpath(*parts[1:])


def build() -> dict[Path, str]:
    """Render everything into memory: relative path -> text."""
    rendered: dict[Path, str] = {}
    for source in content_sources():
        text = read_text(source)
        for harness in HARNESSES:
            target = target_for(source, harness)
            if target in rendered:
                raise RenderError(f"two content files map to {target}")
            rendered[target] = render_text(text, harness)
    return rendered


def owned_paths(harness: str) -> list[Path]:
    paths = []
    for directory in OWNED[harness]:
        if directory.is_dir():
            paths.extend(sorted(p for p in directory.rglob("*") if p.is_file()))
    for file in OWNED_FILES[harness]:
        if file.is_file():
            paths.append(file)
    return paths


def current_tree(rendered: dict[Path, str]) -> list[Path]:
    files: list[Path] = []
    for harness in HARNESSES:
        files.extend(owned_paths(harness))
    return files


def differences(rendered: dict[Path, str]) -> tuple[list[str], list[Path]]:
    problems: list[str] = []
    for target, expected in sorted(rendered.items()):
        path = ROOT / target
        if not path.is_file():
            problems.append(f"missing: {target.as_posix()}")
            continue
        actual = read_text(path).replace("\r\n", "\n")
        if actual != expected:
            problems.append(f"out of date: {target.as_posix()}")
    stale = [path for path in current_tree(rendered) if path not in rendered]
    for path in stale:
        problems.append(f"stale: {path.as_posix()}")
    return problems, stale


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--check",
        action="store_true",
        help="only verify that the rendered files match content/",
    )
    args = parser.parse_args(argv)

    try:
        rendered = build()
    except RenderError as error:
        print(f"render: {error}", file=sys.stderr)
        return 1

    problems, stale = differences(rendered)
    if args.check:
        for problem in problems:
            print(problem, file=sys.stderr)
        if problems:
            print(
                "render: the layouts do not match content/. Run python scripts/render.py",
                file=sys.stderr,
            )
            return 1
        print(f"render: {len(rendered)} files in sync with content/")
        return 0

    for path in stale:
        (ROOT / path).unlink()
        print(f"removed stale {path.as_posix()}")
    written = 0
    for target, text in sorted(rendered.items()):
        path = ROOT / target
        if path.is_file() and read_text(path) == text:
            continue
        write_text(path, text)
        written += 1
    for problem in problems:
        if problem.startswith(("missing", "out of date")):
            print(f"updated {problem.split(': ', 1)[1]}")
    print(f"render: {len(rendered)} files, {written} written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
