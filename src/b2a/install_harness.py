"""One-Command Installer: Install Production Agent Harnesses into Antigravity, Claude Code, and Codex.

Examples:
    # Install all harnesses into an existing project repo:
    b2a-install --tool all --target /path/to/my-repo

    # Install only for Claude Code into current directory:
    b2a-install --tool claude-code --target .

    # Install globally for Antigravity / Gemini CLI, Claude Code, or Codex:
    b2a-install --tool antigravity --global
    b2a-install --tool claude-code --global
    b2a-install --tool codex --global

    # Preview without writing files:
    b2a-install --tool all --target /path/to/my-repo --dry-run
"""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path
from typing import Literal

ToolChoice = Literal["antigravity", "claude-code", "codex", "all"]

_REPO_ROOT = Path(__file__).resolve().parents[2]


def _copy_item(src: Path, dst: Path, dry_run: bool, copied: list[str]) -> None:
    if not src.exists():
        return
    if src.is_dir():
        for child in sorted(src.rglob("*")):
            if child.is_file() and "__pycache__" not in child.parts:
                rel = child.relative_to(src)
                target_file = dst / rel
                copied.append(str(target_file))
                if not dry_run:
                    target_file.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(child, target_file)
    else:
        copied.append(str(dst))
        if not dry_run:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)


def install_harness(
    tool: ToolChoice = "all",
    target: Path | None = None,
    global_install: bool = False,
    dry_run: bool = False,
) -> dict[str, object]:
    """Copy the compiled Production Agent Harness files into a workspace or global tool config."""
    tools = ["antigravity", "claude-code", "codex"] if tool == "all" else [tool]
    copied: list[str] = []

    if global_install:
        home = Path.home()
        if "antigravity" in tools:
            _copy_item(_REPO_ROOT / "harnesses/gemini/GEMINI.md", home / ".gemini/GEMINI.md", dry_run, copied)
            _copy_item(_REPO_ROOT / "harnesses/antigravity/.agent/rules", home / ".gemini/antigravity/rules", dry_run, copied)
            _copy_item(_REPO_ROOT / "harnesses/antigravity/.agent/skills", home / ".gemini/antigravity/skills", dry_run, copied)
            _copy_item(_REPO_ROOT / "harnesses/antigravity/.agent/hooks", home / ".gemini/antigravity/hooks", dry_run, copied)
        if "claude-code" in tools:
            _copy_item(_REPO_ROOT / "harnesses/claude-code/CLAUDE.md", home / ".claude/CLAUDE.md", dry_run, copied)
            _copy_item(_REPO_ROOT / "harnesses/claude-code/.claude/commands", home / ".claude/commands", dry_run, copied)
            _copy_item(_REPO_ROOT / "harnesses/claude-code/.claude/agents", home / ".claude/agents", dry_run, copied)
        if "codex" in tools:
            _copy_item(_REPO_ROOT / "harnesses/codex/AGENTS.md", home / ".codex/AGENTS.md", dry_run, copied)
    else:
        dest = (target or Path(".")).resolve()
        if "antigravity" in tools:
            _copy_item(_REPO_ROOT / "harnesses/gemini/GEMINI.md", dest / "GEMINI.md", dry_run, copied)
            _copy_item(_REPO_ROOT / "harnesses/antigravity/.agent", dest / ".agent", dry_run, copied)
            _copy_item(_REPO_ROOT / "harnesses/antigravity/mcp_config.json", dest / "mcp_config.json", dry_run, copied)
        if "claude-code" in tools:
            _copy_item(_REPO_ROOT / "harnesses/claude-code/CLAUDE.md", dest / "CLAUDE.md", dry_run, copied)
            _copy_item(_REPO_ROOT / "harnesses/claude-code/.claude", dest / ".claude", dry_run, copied)
        if "codex" in tools:
            _copy_item(_REPO_ROOT / "harnesses/codex/AGENTS.md", dest / "AGENTS.md", dry_run, copied)
            _copy_item(_REPO_ROOT / "harnesses/codex/codex_verify.sh", dest / "codex_verify.sh", dry_run, copied)
            _copy_item(_REPO_ROOT / "harnesses/codex/start_problem.sh", dest / "start_problem.sh", dry_run, copied)
        # Always include shared reference sub-files & single-source harness.yaml in workspace installs
        _copy_item(_REPO_ROOT / "config/harness.yaml", dest / "config/harness.yaml", dry_run, copied)
        _copy_item(_REPO_ROOT / "harnesses/shared", dest / "harnesses/shared", dry_run, copied)

    return {
        "tool": tool,
        "scope": "global" if global_install else str((target or Path(".")).resolve()),
        "dry_run": dry_run,
        "files_installed": len(copied),
        "files": copied,
    }


def main() -> None:
    p = argparse.ArgumentParser(
        description="Install Production Agent Harnesses into Google Antigravity, Claude Code, and OpenAI Codex."
    )
    p.add_argument("--tool", choices=["antigravity", "claude-code", "codex", "all"], default="all")
    p.add_argument("--target", type=Path, default=Path("."), help="Target project repo directory (ignored if --global).")
    p.add_argument("--global", dest="global_install", action="store_true", help="Install into user home (~/.gemini, ~/.claude, ~/.codex).")
    p.add_argument("--dry-run", action="store_true", help="Preview files without writing.")
    args = p.parse_args()

    report = install_harness(
        tool=args.tool,
        target=args.target,
        global_install=args.global_install,
        dry_run=args.dry_run,
    )
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
