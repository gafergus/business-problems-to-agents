"""Single-Source-of-Truth Harness Compiler.

Reads `config/harness.yaml` and compiles 100% synced, drift-free Production Agent
Harnesses for:
  - Gemini CLI & Google Antigravity (`harnesses/gemini/GEMINI.md`, `.agent/rules/`, `.agent/hooks/`)
  - Claude Code (`harnesses/claude-code/CLAUDE.md`, `.claude/settings.json`, `.claude/agents/*.md`)
  - OpenAI Codex (`harnesses/codex/AGENTS.md`, `codex_verify.sh`)
  - Scoped subdirectory rules templates (`harnesses/templates/scoped_rules/*.md`)
  - SHA-256 parity manifest (`harnesses/compiled_manifest.json`) verified by Harness Doctor.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

import yaml


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def load_harness_spec(path: Path = Path("config/harness.yaml")) -> tuple[dict[str, Any], str]:
    raw = path.read_text(encoding="utf-8")
    return yaml.safe_load(raw), _sha256_text(raw)


def _render_rules_markdown(title: str, spec: dict[str, Any], spec_hash: str) -> str:
    never_lines = "\n".join(f"- {item}" for item in spec["never_do"])
    ask_lines = "\n".join(f"- {item}" for item in spec["ask_before_acting"])
    term_lines = "\n".join(f"- {item}" for item in spec.get("terminal_states", []))
    verify_cmds = " && ".join(spec["mandatory_verification_commands"])
    b = spec["budgets"]
    tfe = spec.get("tool_failure_envelope", {})
    rec = spec.get("reconciliation_protocol", {})
    ap = spec.get("approval_packet_schema", {})
    sub_rows = "\n".join(
        f"| `{s['name']}` | `{s['access']}` | {s['role']} |"
        for s in spec["subagents"]
    )
    return f"""<!-- COMPILED FROM config/harness.yaml (hash={spec_hash}) — DO NOT HAND-EDIT; RUN `make compile-harness` -->
# {title}

> **Philosophy:** {spec['project_philosophy']}

## Task Contract & Distinct Terminal States (v3.0)
- Separate immutable requirements/constraints from mutable `working_hypotheses` in `harnesses/templates/CONTRACT.yaml`.
- Maintain durable `TASK_STATE.yaml` (`confirmed`, **`rejected` hypotheses with evidence**, `next`, `unverified`) separately from long-term memory (which carries `scope`, `provenance`, and `expires_at` TTL).
- Never report incomplete work as finished; emit one explicit terminal state:
{term_lines}

## Budgets & Anti-Doom-Loop Guardrails
- **Max tool calls per task:** `{b['max_tool_calls_per_task']}`
- **Anti-doom-loop rule:** After `{b['max_consecutive_test_failures_before_rca']}` consecutive test failures, STOP patching and run root-cause analysis (`debugging-root-cause` skill).
- **Online agent step budget:** `{b['max_agent_steps_online']}` | **Max run cost:** `${b['max_token_cost_usd_per_run']:.2f}`
- **Tool failure taxonomy:** Distinguish `{", ".join(tfe.get("statuses", []))}` — {tfe.get("rule", "")}

## Never Do (Hard Invariants)
{never_lines}

## Ask Before Acting & Approval Packets (Human-Gated Boundaries)
{ask_lines}
- **Required Approval Packet fields:** `{", ".join(ap.get("required_fields", []))}` — {ap.get("rule", "")}

## Reconciliation Recovery & Artifact-Bound Verification
- **External action states:** `{" -> ".join(rec.get("external_action_states", []))}`
- **Rule:** {rec.get("rule", "")}

## Subagent Isolation, Compact Handoffs & Partial Returns
| Subagent | Access Tier | Role |
| :--- | :--- | :--- |
{sub_rows}
- Pass compact `HANDOFF_PACKAGE.yaml` (artifacts + criteria, never raw chat logs); return failing units via `REJECTION_RETURN.yaml` to preserve verified code.
- Before parallelizing, verify zero shared file/DB/browser side effects and declare the branch-combining rule upfront.

## Shared Reference Sub-Files (Progressive Disclosure)
- Task Contract & State Templates: `harnesses/templates/CONTRACT.yaml`, `TASK_STATE.yaml`, `HANDOFF_PACKAGE.yaml`, `REJECTION_RETURN.yaml`
- MCP Provider Directory & Permission Tiers: `harnesses/shared/USEFUL_MCP_SERVERS.md`
- Long-Term Storage & Memory Architecture: `harnesses/shared/LONG_TERM_STORAGE.md`
- Stakeholder Buy-In Artifacts & Webpages Timing: `harnesses/shared/BUY_IN_ARTIFACTS_GUIDE.md`
- Session Handoff Protocol: `harnesses/templates/HANDOFF.md`
- Production Change Control Checklist: `harnesses/shared/PRODUCTION_CHANGE_CHECKLIST.md`

## Entry Point: Starting a New Business Problem
- **Terminal Interactive Q&A:** `b2a-start` (or `make start-interactive`)
- **Claude Code:** `/start-business-problem` (`.claude/commands/start-business-problem.md`)
- **Gemini CLI / Google Antigravity:** Invoke `business-problem-wizard` skill
- **OpenAI Codex:** `./start_problem.sh --name <project> --out <dir>`
- **Sync Official Foundation MCP Directory:** `b2a-sync-mcp` (or `make sync-mcp-registry`)

## Mandatory Verification Gate (Exit Code 0 Required)
```bash
{verify_cmds}
```
"""


def compile_all_harnesses(repo_root: Path = Path(".")) -> dict[str, Any]:
    spec_path = repo_root / "config/harness.yaml"
    spec, spec_hash = load_harness_spec(spec_path)
    written: dict[str, str] = {}

    def _emit(rel: str, content: str) -> None:
        p = repo_root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
        written[rel] = _sha256_text(content)

    # 1. Root tool instruction files (synced from single source of truth)
    _emit(
        "harnesses/gemini/GEMINI.md",
        _render_rules_markdown("GEMINI.md — Production Agent Harness (Gemini CLI & Google Antigravity)", spec, spec_hash),
    )
    _emit(
        "harnesses/claude-code/CLAUDE.md",
        _render_rules_markdown("CLAUDE.md — Production Agent Harness (Claude Code)", spec, spec_hash),
    )
    _emit(
        "harnesses/codex/AGENTS.md",
        _render_rules_markdown("AGENTS.md — Production Agent Harness (OpenAI Codex)", spec, spec_hash),
    )
    _emit(
        "harnesses/antigravity/.agent/rules/eval-first-engineering.md",
        _render_rules_markdown("Rule: Eval-First & Auditable Engineering (Google Antigravity)", spec, spec_hash),
    )

    # 2. Claude Code isolated subagent definitions (.claude/agents/*.md)
    for sub in spec["subagents"]:
        sub_md = f"""<!-- COMPILED FROM config/harness.yaml (hash={spec_hash}) -->
---
name: {sub['name']}
description: {sub['role']}
access_tier: {sub['access']}
---

# Subagent: {sub['name']}

- **Role:** {sub['role']}
- **Access Tier:** `{sub['access']}`
- **Allowed Tools:** `{", ".join(sub['allowed_tools'])}`
- **Required Handoff Output:** {sub['handoff_output']}
"""
        _emit(f"harnesses/claude-code/.claude/agents/{sub['name']}.md", sub_md)

    # 3. Claude Code settings.json with full hook lifecycle (PreToolUse, PostToolUse, Stop)
    claude_settings = {
        "_compiled_from": f"config/harness.yaml#{spec_hash}",
        "permissions": {
            "deny": [
                "Read(**/holdout/**)",
                "Read(**/*holdout_sealed*)",
                "Read(**/.env)",
                "Bash(rm -rf *)",
                "Bash(git push --force*)",
            ]
        },
        "hooks": {
            "PreToolUse": [
                {
                    "matcher": "Bash",
                    "hooks": [
                        {
                            "type": "command",
                            "command": "python3 harnesses/antigravity/.agent/hooks/destructive_and_holdout_guard.py",
                        }
                    ],
                }
            ],
            "PostToolUse": [
                {
                    "matcher": "Write|Edit",
                    "hooks": [
                        {
                            "type": "command",
                            "command": "python3 harnesses/antigravity/.agent/hooks/pii_log_scanner_hook.py",
                        }
                    ],
                }
            ],
            "SessionStart": [
                {
                    "hooks": [
                        {
                            "type": "command",
                            "command": "python3 harnesses/antigravity/.agent/hooks/session_context_injector.py",
                        }
                    ]
                }
            ],
            "Stop": [
                {
                    "hooks": [
                        {
                            "type": "command",
                            "command": "make test && make eval-check",
                        }
                    ]
                }
            ],
        },
    }
    _emit("harnesses/claude-code/.claude/settings.json", json.dumps(claude_settings, indent=2) + "\n")

    # 4. Codex verification script
    codex_sh = "#!/usr/bin/env bash\n"
    codex_sh += f"# COMPILED FROM config/harness.yaml (hash={spec_hash})\n"
    codex_sh += "set -euo pipefail\necho '=== Codex Deterministic Verification Gate ==='\n"
    for cmd in spec["mandatory_verification_commands"]:
        codex_sh += f"{cmd}\n"
    codex_sh += "echo '=== ALL GATES PASSED ==='\n"
    _emit("harnesses/codex/codex_verify.sh", codex_sh)

    # 5. Scoped subdirectory rules templates
    for scope, rule_text in spec["scoped_rules"].items():
        _emit(
            f"harnesses/templates/scoped_rules/{scope}_RULES.md",
            f"<!-- COMPILED FROM config/harness.yaml (hash={spec_hash}) -->\n# Scoped Rules: `{scope}/`\n\n- {rule_text}\n",
        )

    # 6. Parity manifest
    manifest = {
        "source": "config/harness.yaml",
        "source_hash": spec_hash,
        "version": spec["version"],
        "compiled_files": written,
    }
    manifest_path = repo_root / "harnesses/compiled_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def main() -> None:
    p = argparse.ArgumentParser(description="Compile synced Production Agent Harnesses from config/harness.yaml.")
    p.add_argument("--repo", type=Path, default=Path("."))
    args = p.parse_args()
    manifest = compile_all_harnesses(args.repo)
    print(
        f"Compiled {len(manifest['compiled_files'])} synced harness files from config/harness.yaml "
        f"(hash={manifest['source_hash']})"
    )


if __name__ == "__main__":
    main()
