"""Safe, Non-Destructive Installer for Production Agent Harnesses (Antigravity, Claude Code, Codex).

Conflict-handling modes (`--mode`):
    skip      (default) Keep all existing files untouched; install only missing files.
    merge     Backup existing files to `.harness-backup/`, then idempotently merge Markdown
              instruction files (via marker blocks) and deep-merge JSON configs (hooks/MCPs).
    adopt     Detect & keep the repository's existing harness untouched; emit an adoption
              audit report (plus optional v3.0 templates if missing).
    overwrite Backup existing files first, then replace with compiled harness files.

Examples:
    # Safely add missing harness files without touching existing configs (default):
    b2a-install --tool all --target /path/to/my-repo --mode skip

    # Non-destructively merge into existing CLAUDE.md / GEMINI.md / settings.json / mcp_config.json:
    b2a-install --tool all --target /path/to/my-repo --mode merge

    # Use existing harness untouched and audit what is already present:
    b2a-install --tool all --target /path/to/my-repo --mode adopt

    # Preview without writing files:
    b2a-install --tool all --target /path/to/my-repo --mode merge --dry-run
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import shutil
from pathlib import Path
from typing import Any, Literal

ToolChoice = Literal["antigravity", "claude-code", "codex", "all"]
InstallMode = Literal["skip", "merge", "adopt", "overwrite"]
TierChoice = Literal["global", "repo", "subdir", "layered"]

_REPO_ROOT = Path(__file__).resolve().parents[2]
_BEGIN_MARKER = "<!-- BEGIN:HARNESS-ENGINEERING-V3 -->"
_END_MARKER = "<!-- END:HARNESS-ENGINEERING-V3 -->"
_MARKER_RE = re.compile(
    re.escape(_BEGIN_MARKER) + r".*?" + re.escape(_END_MARKER),
    re.DOTALL,
)


def detect_existing_harness(dest: Path) -> dict[str, Any]:
    """Inspect a target repository for any existing agent harness files."""
    candidates = [
        "GEMINI.md",
        "CLAUDE.md",
        "AGENTS.md",
        ".agent/rules",
        ".agent/skills",
        ".agent/hooks",
        ".claude/settings.json",
        ".claude/agents",
        ".claude/commands",
        "mcp_config.json",
        "config/harness.yaml",
        "codex_verify.sh",
    ]
    found = [rel for rel in candidates if (dest / rel).exists()]
    return {
        "has_existing_harness": bool(found),
        "detected_paths": found,
        "count": len(found),
    }


def _backup_file(dst: Path, backup_root: Path, base_dir: Path, dry_run: bool, backed_up: list[str]) -> None:
    if not dst.exists():
        return
    try:
        rel = dst.relative_to(base_dir)
    except ValueError:
        rel = Path(dst.name)
    bpath = backup_root / rel
    backed_up.append(str(bpath))
    if not dry_run:
        bpath.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(dst, bpath)


def _merge_markdown(existing: str, incoming: str) -> str:
    managed_block = f"{_BEGIN_MARKER}\n{incoming.strip()}\n{_END_MARKER}"
    if _MARKER_RE.search(existing):
        return _MARKER_RE.sub(lambda _: managed_block, existing)
    sep = "\n\n" if existing.strip() else ""
    return f"{existing.rstrip()}{sep}{managed_block}\n"


def _deep_merge_json(existing: Any, incoming: Any) -> Any:
    """Recursively merge JSON dicts and deduplicate lists while preserving all existing user keys."""
    if isinstance(existing, dict) and isinstance(incoming, dict):
        merged = dict(existing)
        for k, v in incoming.items():
            if k in merged:
                merged[k] = _deep_merge_json(merged[k], v)
            else:
                merged[k] = v
        return merged
    if isinstance(existing, list) and isinstance(incoming, list):
        merged_list = list(existing)
        for item in incoming:
            if item not in merged_list:
                merged_list.append(item)
        return merged_list
    return existing  # Preserve existing scalar user setting on conflict


def _install_file(
    src: Path,
    dst: Path,
    mode: InstallMode,
    dry_run: bool,
    backup_root: Path,
    base_dir: Path,
    report: dict[str, list[str]],
) -> None:
    if not dst.exists():
        report["installed"].append(str(dst))
        if not dry_run:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
        return

    if mode == "skip":
        report["skipped"].append(str(dst))
        return

    if mode == "overwrite":
        _backup_file(dst, backup_root, base_dir, dry_run, report["backed_up"])
        report["overwritten"].append(str(dst))
        if not dry_run:
            shutil.copy2(src, dst)
        return

    if mode == "merge":
        suffix = dst.suffix.lower()
        if suffix == ".md":
            _backup_file(dst, backup_root, base_dir, dry_run, report["backed_up"])
            report["merged"].append(str(dst))
            if not dry_run:
                merged_md = _merge_markdown(dst.read_text(encoding="utf-8"), src.read_text(encoding="utf-8"))
                dst.write_text(merged_md, encoding="utf-8")
            return
        if suffix == ".json":
            try:
                old_obj = json.loads(dst.read_text(encoding="utf-8"))
                new_obj = json.loads(src.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                report["skipped"].append(str(dst))
                return
            _backup_file(dst, backup_root, base_dir, dry_run, report["backed_up"])
            report["merged"].append(str(dst))
            if not dry_run:
                merged_obj = _deep_merge_json(old_obj, new_obj)
                dst.write_text(json.dumps(merged_obj, indent=2) + "\n", encoding="utf-8")
            return
        # Non-mergeable scripts/YAML: preserve existing user file
        report["skipped"].append(str(dst))


def _copy_item(
    src: Path,
    dst: Path,
    mode: InstallMode,
    dry_run: bool,
    backup_root: Path,
    base_dir: Path,
    report: dict[str, list[str]],
) -> None:
    if not src.exists():
        return
    if src.is_dir():
        for child in sorted(src.rglob("*")):
            if child.is_file() and "__pycache__" not in child.parts:
                rel = child.relative_to(src)
                _install_file(child, dst / rel, mode, dry_run, backup_root, base_dir, report)
    else:
        _install_file(src, dst, mode, dry_run, backup_root, base_dir, report)


def _render_subdir_rule_md(tool_file: str, subdir_rel: str, rule_text: str) -> str:
    return (
        f"# Scoped Local Rules ({subdir_rel}/ — {tool_file})\n\n"
        f"> **Tier:** Subdirectory (More Local) — extends and overrides repo-root rules when editing `{subdir_rel}/`.\n\n"
        f"## Directory Invariants\n"
        f"- {rule_text}\n"
        f"- Keep diffs strictly scoped to `{subdir_rel}/` unless `CONTRACT.yaml` explicitly authorizes cross-directory edits.\n"
        f"- Run relevant unit tests and zero-model checks before handing off.\n"
    )


def _write_generated_md(
    dst: Path,
    content: str,
    mode: InstallMode,
    dry_run: bool,
    backup_root: Path,
    base_dir: Path,
    report: dict[str, list[str]],
) -> None:
    if not dst.exists():
        report["installed"].append(str(dst))
        if not dry_run:
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_text(content, encoding="utf-8")
        return
    if mode == "skip":
        report["skipped"].append(str(dst))
        return
    if mode == "overwrite":
        _backup_file(dst, backup_root, base_dir, dry_run, report["backed_up"])
        report["overwritten"].append(str(dst))
        if not dry_run:
            dst.write_text(content, encoding="utf-8")
        return
    if mode == "merge":
        _backup_file(dst, backup_root, base_dir, dry_run, report["backed_up"])
        report["merged"].append(str(dst))
        if not dry_run:
            dst.write_text(_merge_markdown(dst.read_text(encoding="utf-8"), content), encoding="utf-8")


def _install_subdir_tier(
    dest: Path,
    tools: list[str],
    mode: InstallMode,
    dry_run: bool,
    backup_root: Path,
    report: dict[str, list[str]],
    custom_subdir: str | None = None,
    custom_rule: str | None = None,
) -> None:
    import yaml

    tool_files = []
    if "antigravity" in tools:
        tool_files.append("GEMINI.md")
    if "claude-code" in tools:
        tool_files.append("CLAUDE.md")
    if "codex" in tools:
        tool_files.append("AGENTS.md")

    if custom_subdir:
        rule_map = {
            custom_subdir.strip("/"): custom_rule
            or f"Enforce strict typed contracts, zero PII in logs, and targeted regression tests inside `{custom_subdir}`."
        }
    else:
        spec_path = dest / "config/harness.yaml"
        if not spec_path.exists():
            spec_path = _REPO_ROOT / "config/harness.yaml"
        spec = yaml.safe_load(spec_path.read_text(encoding="utf-8")) or {}
        rule_map = spec.get("scoped_rules", {})

    for subdir_rel, rule_text in rule_map.items():
        for fname in tool_files:
            md = _render_subdir_rule_md(fname, subdir_rel, str(rule_text))
            _write_generated_md(dest / subdir_rel / fname, md, mode, dry_run, backup_root, dest, report)


def install_harness(
    tool: ToolChoice = "all",
    target: Path | None = None,
    global_install: bool = False,
    dry_run: bool = False,
    mode: InstallMode = "skip",
    tier: TierChoice = "repo",
    subdir: str | None = None,
    subdir_rule: str | None = None,
    personal_override: bool = False,
) -> dict[str, Any]:
    """Install, safely merge, or adopt Production Agent Harnesses across Global, Repo, and Subdir tiers."""
    tools = ["antigravity", "claude-code", "codex"] if tool == "all" else [tool]
    effective_tier: TierChoice = "global" if (global_install and tier == "repo") else tier
    base_dir = Path.home() if effective_tier == "global" else (target or Path(".")).resolve()
    ts = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    backup_root = base_dir / ".harness-backup" / ts

    existing = detect_existing_harness(base_dir)
    report: dict[str, list[str]] = {
        "installed": [],
        "merged": [],
        "skipped": [],
        "overwritten": [],
        "backed_up": [],
    }

    if mode == "adopt":
        adopt_manifest = {
            "mode": "adopt",
            "adopted_at_utc": ts,
            "existing_harness": existing,
            "message": (
                "Existing harness detected and preserved untouched."
                if existing["has_existing_harness"]
                else "No existing harness detected; run with --mode skip or --mode merge to install."
            ),
        }
        return {
            "tool": tool,
            "tier": effective_tier,
            "mode": mode,
            "scope": "global" if effective_tier == "global" else str(base_dir),
            "dry_run": dry_run,
            "existing_harness": existing,
            "files_installed": 0,
            "files_merged": 0,
            "files_skipped": len(existing["detected_paths"]),
            "files": [],
            "adopt_report": adopt_manifest,
        }

    if effective_tier == "global" or (effective_tier == "layered" and global_install):
        home = Path.home()
        if "antigravity" in tools:
            _copy_item(_REPO_ROOT / "harnesses/gemini/GEMINI.md", home / ".gemini/GEMINI.md", mode, dry_run, backup_root, home, report)
            _copy_item(_REPO_ROOT / "harnesses/antigravity/.agent/rules", home / ".gemini/antigravity/rules", mode, dry_run, backup_root, home, report)
            _copy_item(_REPO_ROOT / "harnesses/antigravity/.agent/skills", home / ".gemini/antigravity/skills", mode, dry_run, backup_root, home, report)
            _copy_item(_REPO_ROOT / "harnesses/antigravity/.agent/hooks", home / ".gemini/antigravity/hooks", mode, dry_run, backup_root, home, report)
        if "claude-code" in tools:
            _copy_item(_REPO_ROOT / "harnesses/claude-code/CLAUDE.md", home / ".claude/CLAUDE.md", mode, dry_run, backup_root, home, report)
            _copy_item(_REPO_ROOT / "harnesses/claude-code/.claude/commands", home / ".claude/commands", mode, dry_run, backup_root, home, report)
            _copy_item(_REPO_ROOT / "harnesses/claude-code/.claude/agents", home / ".claude/agents", mode, dry_run, backup_root, home, report)
        if "codex" in tools:
            _copy_item(_REPO_ROOT / "harnesses/codex/AGENTS.md", home / ".codex/AGENTS.md", mode, dry_run, backup_root, home, report)

    if effective_tier in ("repo", "layered"):
        dest = (target or Path(".")).resolve()
        if "antigravity" in tools:
            _copy_item(_REPO_ROOT / "harnesses/gemini/GEMINI.md", dest / "GEMINI.md", mode, dry_run, backup_root, dest, report)
            _copy_item(_REPO_ROOT / "harnesses/antigravity/.agent", dest / ".agent", mode, dry_run, backup_root, dest, report)
            _copy_item(_REPO_ROOT / "harnesses/antigravity/mcp_config.json", dest / "mcp_config.json", mode, dry_run, backup_root, dest, report)
        if "claude-code" in tools:
            _copy_item(_REPO_ROOT / "harnesses/claude-code/CLAUDE.md", dest / "CLAUDE.md", mode, dry_run, backup_root, dest, report)
            _copy_item(_REPO_ROOT / "harnesses/claude-code/.claude", dest / ".claude", mode, dry_run, backup_root, dest, report)
        if "codex" in tools:
            _copy_item(_REPO_ROOT / "harnesses/codex/AGENTS.md", dest / "AGENTS.md", mode, dry_run, backup_root, dest, report)
            _copy_item(_REPO_ROOT / "harnesses/codex/codex_verify.sh", dest / "codex_verify.sh", mode, dry_run, backup_root, dest, report)
            _copy_item(_REPO_ROOT / "harnesses/codex/start_problem.sh", dest / "start_problem.sh", mode, dry_run, backup_root, dest, report)
        _copy_item(_REPO_ROOT / "config/harness.yaml", dest / "config/harness.yaml", mode, dry_run, backup_root, dest, report)
        _copy_item(_REPO_ROOT / "harnesses/shared", dest / "harnesses/shared", mode, dry_run, backup_root, dest, report)
        _copy_item(_REPO_ROOT / "harnesses/templates", dest / "harnesses/templates", mode, dry_run, backup_root, dest, report)
        if personal_override:
            if "claude-code" in tools:
                _write_generated_md(
                    dest / "CLAUDE.local.md",
                    "# Personal Local Overrides (Gitignored)\n- Add local sandbox URLs or personal developer overrides here.\n",
                    mode, dry_run, backup_root, dest, report,
                )
            if "codex" in tools:
                _write_generated_md(
                    dest / "AGENTS.override.md",
                    "# Personal Local Overrides (Gitignored)\n- Local developer overrides for OpenAI Codex; takes precedence over AGENTS.md.\n",
                    mode, dry_run, backup_root, dest, report,
                )

    if effective_tier in ("subdir", "layered"):
        dest = (target or Path(".")).resolve()
        _install_subdir_tier(dest, tools, mode, dry_run, backup_root, report, custom_subdir=subdir, custom_rule=subdir_rule)

    all_touched = report["installed"] + report["merged"] + report["overwritten"]
    return {
        "tool": tool,
        "tier": effective_tier,
        "mode": mode,
        "scope": "global" if effective_tier == "global" else str((target or Path(".")).resolve()),
        "dry_run": dry_run,
        "existing_harness": existing,
        "files_installed": len(report["installed"]),
        "files_merged": len(report["merged"]),
        "files_skipped": len(report["skipped"]),
        "files_overwritten": len(report["overwritten"]),
        "backups_created": len(report["backed_up"]),
        "files": all_touched,
        "details": report,
    }


def main() -> None:
    p = argparse.ArgumentParser(
        description="Safely install, merge, or adopt Production Agent Harnesses across Global, Repo, and Subdir tiers."
    )
    p.add_argument("--tool", choices=["antigravity", "claude-code", "codex", "all"], default="all")
    p.add_argument("--target", type=Path, default=Path("."), help="Target project repo directory (ignored if --tier global).")
    p.add_argument("--tier", choices=["global", "repo", "subdir", "layered"], default="repo", help="Precedence tier: global (~), repo (<repo>/), subdir (<repo>/<subdir>/), or layered (repo + all scoped subdirs).")
    p.add_argument("--subdir", type=str, default=None, help="Custom subdirectory path for --tier subdir (e.g. services/payments).")
    p.add_argument("--subdir-rule", type=str, default=None, help="Custom invariant rule text for --subdir.")
    p.add_argument("--personal-override", action="store_true", help="Also scaffold gitignored CLAUDE.local.md / AGENTS.override.md.")
    p.add_argument(
        "--mode",
        choices=["skip", "merge", "adopt", "overwrite"],
        default="skip",
        help="Conflict handling: skip (default), merge (safe marker/JSON merge + backup), adopt (keep existing untouched), overwrite (backup + replace).",
    )
    p.add_argument("--global", dest="global_install", action="store_true", help="Install into user home (~/.gemini, ~/.claude, ~/.codex).")
    p.add_argument("--dry-run", action="store_true", help="Preview actions without writing.")
    args = p.parse_args()

    report = install_harness(
        tool=args.tool,
        target=args.target,
        global_install=args.global_install,
        dry_run=args.dry_run,
        mode=args.mode,
        tier=args.tier,
        subdir=args.subdir,
        subdir_rule=args.subdir_rule,
        personal_override=args.personal_override,
    )
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
