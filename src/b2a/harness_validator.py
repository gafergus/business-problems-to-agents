"""Business-Problems-to-Agents: Architecture Decision Scorer & Agent Harness Validator."""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


@dataclass
class ProblemProfile:
    name: str
    records_per_day: int
    latency_budget_ms: int
    ambiguity_level: str  # low | medium | high
    cost_of_false_action: str  # low | medium | catastrophic
    requires_multi_tool_investigation: bool


def recommend_architecture(profile: ProblemProfile) -> dict[str, Any]:
    """Map a real business problem to Deterministic, Offline-LLM-Compiled, or Bounded Agentic."""
    if profile.ambiguity_level == "low" and not profile.requires_multi_tool_investigation and profile.records_per_day < 1_000_000:
        pattern = "PURE_DETERMINISTIC_SOFTWARE"
        rationale = "Low ambiguity and low volume do not need an LLM at all; ship clean deterministic code."
    elif profile.records_per_day >= 1_000_000 or profile.latency_budget_ms <= 50:
        pattern = "OFFLINE_LLM_COMPILED_DETERMINISTIC_HOT_PATH"
        rationale = (
            "Volume (>=1M/day) or strict latency (<=50ms) forbids LLMs on the hot path. "
            "Use LLMs offline to compile validated configs/rules/blocking keys, and run pure code in production."
        )
    elif profile.requires_multi_tool_investigation or profile.ambiguity_level == "high":
        pattern = "BOUNDED_AGENTIC_WITH_DETERMINISTIC_SAFETY_LAYERS"
        rationale = (
            "Manageable volume with high ambiguity/multi-tool triage justifies an online bounded agent, "
            "wrapped in deterministic second-reading policy layers, hash-chained audit logs, and pre-registered evals."
        )
    else:
        pattern = "PURE_DETERMINISTIC_SOFTWARE"
        rationale = "Low ambiguity and low volume do not need an LLM at all; ship clean deterministic code."

    return {
        "problem": profile.name,
        "recommended_pattern": pattern,
        "rationale": rationale,
        "required_guardrails": [
            "pre-registered targets.json",
            "baseline paired McNemar comparison",
            "zero-model-call replay check",
            "safety-layer ablation" if "AGENTIC" in pattern else "blocking/scoring layer ablation",
            "pass^k repeat-trial reliability" if "AGENTIC" in pattern else "asymmetric overlay threshold",
        ],
    }


def validate_agent_harness(repo_root: Path) -> dict[str, Any]:
    """Harness Doctor: Verify presence of all 10 pillars AND semantic parity with config/harness.yaml."""
    checks = {
        "single_source_harness_yaml": (repo_root / "config/harness.yaml").exists(),
        "compiled_manifest": (repo_root / "harnesses/compiled_manifest.json").exists(),
        "gemini_md": (repo_root / "harnesses/gemini/GEMINI.md").exists(),
        "antigravity_rules": (repo_root / "harnesses/antigravity/.agent/rules/eval-first-engineering.md").exists(),
        "antigravity_skill_eval": (repo_root / "harnesses/antigravity/.agent/skills/progressive-eval-workflow/SKILL.md").exists(),
        "antigravity_skill_triage": (repo_root / "harnesses/antigravity/.agent/skills/architecture-triage/SKILL.md").exists(),
        "antigravity_skill_prod": (repo_root / "harnesses/antigravity/.agent/skills/production-change-control/SKILL.md").exists(),
        "antigravity_skill_memory": (repo_root / "harnesses/antigravity/.agent/skills/long-term-memory-ops/SKILL.md").exists(),
        "antigravity_skill_dir_maker": (repo_root / "harnesses/antigravity/.agent/skills/directory-maker/SKILL.md").exists(),
        "antigravity_skill_evals_maker": (repo_root / "harnesses/antigravity/.agent/skills/evals-maker/SKILL.md").exists(),
        "antigravity_skill_mcp_discovery": (repo_root / "harnesses/antigravity/.agent/skills/mcp-discovery-and-wiring/SKILL.md").exists(),
        "antigravity_skill_debugging": (repo_root / "harnesses/antigravity/.agent/skills/debugging-root-cause/SKILL.md").exists(),
        "antigravity_skill_pr_review": (repo_root / "harnesses/antigravity/.agent/skills/pr-review-security-audit/SKILL.md").exists(),
        "antigravity_skill_migration": (repo_root / "harnesses/antigravity/.agent/skills/prompt-schema-migration/SKILL.md").exists(),
        "antigravity_skill_incident": (repo_root / "harnesses/antigravity/.agent/skills/incident-to-pinned-eval/SKILL.md").exists(),
        "antigravity_hook_gate": (repo_root / "harnesses/antigravity/.agent/hooks/pre_commit_eval_gate.sh").exists(),
        "antigravity_hook_pii": (repo_root / "harnesses/antigravity/.agent/hooks/pii_log_scanner_hook.py").exists(),
        "antigravity_hook_guard": (repo_root / "harnesses/antigravity/.agent/hooks/destructive_and_holdout_guard.py").exists(),
        "antigravity_hook_session": (repo_root / "harnesses/antigravity/.agent/hooks/session_context_injector.py").exists(),
        "antigravity_mcp": (repo_root / "harnesses/antigravity/mcp_config.json").exists(),
        "claude_code_md": (repo_root / "harnesses/claude-code/CLAUDE.md").exists(),
        "claude_code_hooks": (repo_root / "harnesses/claude-code/.claude/settings.json").exists(),
        "claude_code_command": (repo_root / "harnesses/claude-code/.claude/commands/run-eval-gate.md").exists(),
        "claude_code_subagent_researcher": (repo_root / "harnesses/claude-code/.claude/agents/researcher.md").exists(),
        "claude_code_subagent_reviewer": (repo_root / "harnesses/claude-code/.claude/agents/adversarial-reviewer.md").exists(),
        "codex_agents_md": (repo_root / "harnesses/codex/AGENTS.md").exists(),
        "codex_verify_script": (repo_root / "harnesses/codex/codex_verify.sh").exists(),
        "template_spec": (repo_root / "harnesses/templates/SPEC.md").exists(),
        "template_plan": (repo_root / "harnesses/templates/PLAN.md").exists(),
        "template_adr": (repo_root / "harnesses/templates/ADR_0001.md").exists(),
        "template_handoff": (repo_root / "harnesses/templates/HANDOFF.md").exists(),
        "template_contract_yaml": (repo_root / "harnesses/templates/CONTRACT.yaml").exists(),
        "template_task_state_yaml": (repo_root / "harnesses/templates/TASK_STATE.yaml").exists(),
        "template_handoff_package_yaml": (repo_root / "harnesses/templates/HANDOFF_PACKAGE.yaml").exists(),
        "template_rejection_return_yaml": (repo_root / "harnesses/templates/REJECTION_RETURN.yaml").exists(),
        "shared_buy_in_guide": (repo_root / "harnesses/shared/BUY_IN_ARTIFACTS_GUIDE.md").exists(),
        "shared_mcp_catalog": (repo_root / "harnesses/shared/USEFUL_MCP_SERVERS.md").exists(),
        "shared_long_term_storage": (repo_root / "harnesses/shared/LONG_TERM_STORAGE.md").exists(),
        "shared_subagent_roles": (repo_root / "harnesses/shared/SUBAGENT_ROLES.md").exists(),
        "shared_prod_checklist": (repo_root / "harnesses/shared/PRODUCTION_CHANGE_CHECKLIST.md").exists(),
        "comparison_matrix": (repo_root / "harnesses/COMPARISON.md").exists(),
    }

    # Semantic parity check: ensure compiled_manifest matches live config/harness.yaml hash
    parity_ok = False
    manifest_p = repo_root / "harnesses/compiled_manifest.json"
    spec_p = repo_root / "config/harness.yaml"
    if manifest_p.exists() and spec_p.exists():
        import hashlib

        manifest = json.loads(manifest_p.read_text(encoding="utf-8"))
        live_hash = hashlib.sha256(spec_p.read_text(encoding="utf-8").encode("utf-8")).hexdigest()[:16]
        parity_ok = manifest.get("source_hash") == live_hash
    checks["semantic_parity_with_harness_yaml"] = parity_ok

    passed = sum(1 for v in checks.values() if v)
    return {"all_passed": passed == len(checks), "passed": passed, "total": len(checks), "checks": checks}


def main() -> None:
    p = argparse.ArgumentParser(description="Agent Harness Validator & Architecture Decision Scorer.")
    p.add_argument("--repo", type=Path, default=Path("."))
    p.add_argument("--demo-architecture-score", action="store_true")
    args = p.parse_args()

    if args.demo_architecture_score:
        examples = [
            ProblemProfile("Healthcare Patient EMPI (100M+ records)", 15_000_000, 15, "medium", "catastrophic", False),
            ProblemProfile("B2B Procurement & BEC Invoice Triage", 2_500, 3000, "high", "catastrophic", True),
            ProblemProfile("Internal CSV Currency Conversion", 500, 10, "low", "low", False),
        ]
        print("=== Business Problem -> Architecture Decision Matrix ===")
        for ex in examples:
            rec = recommend_architecture(ex)
            print(f"\n• {rec['problem']}\n  -> Pattern:   {rec['recommended_pattern']}\n  -> Rationale: {rec['rationale']}")
        return

    res = validate_agent_harness(args.repo)
    print(f"=== Production Agent Harness Validation ({res['passed']}/{res['total']}) ===")
    print(json.dumps(res, indent=2))
    if not res["all_passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
