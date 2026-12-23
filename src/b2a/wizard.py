"""Entry Point Wizard: Business Problem Elements -> Complete Production Agent Harness.

Guides a user (via CLI or Web Studio) from a raw business problem to:
  1. Structured problem definition (`SPEC.md`, `PLAN.md`, `ADR-0001.md`, `HANDOFF.md`)
  2. Architecture pattern selection (Deterministic vs Offline-Compiled vs Bounded Agentic)
  3. Exact specialist agents & isolated subagent roles to use
  4. Recommended MCP servers from Foundation Provider Directories (with Tier 0/1/2 permissions)
  5. When to build stakeholder buy-in artifacts & interactive webpages (Pre-v0, Post-v1, Pre-Launch)
  6. One-command generation of the full governed project directory + 4-suite eval harness!
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from b2a.directory_maker import PatternType, create_project_directory
from b2a.evals_maker import create_eval_suite
from b2a.harness_validator import ProblemProfile, recommend_architecture


@dataclass
class BusinessProblemIntake:
    project_name: str
    business_pain: str
    records_per_day: int
    latency_budget_ms: int
    ambiguity_level: str = "high"  # low | medium | high
    cost_of_false_action: str = "catastrophic"  # low | medium | catastrophic
    requires_multi_tool_investigation: bool = True
    data_sources: list[str] = field(default_factory=lambda: ["postgres", "email_or_docs"])
    has_pii_or_financial_data: bool = True


def recommend_mcp_servers(intake: BusinessProblemIntake, pattern: str) -> list[dict[str, str]]:
    """Suggest foundation-provider MCP servers with Tier 0/1/2 least-privilege classification."""
    mcps: list[dict[str, str]] = [
        {"name": "git", "provider": "Anthropic Official", "tier": "Tier 0 (Read-Only)", "why": "Inspect diffs, history, and commit provenance"},
        {"name": "github", "provider": "GitHub Official", "tier": "Tier 2 (Human-Gated Write)", "why": "PR reviews, CI status, and gated release workflows"},
        {"name": "sqlite-long-term-memory", "provider": "Anthropic Official", "tier": "Tier 0/1 (Local Redacted)", "why": "Query hash-chained audit ledger & FTS5 episodic memory"},
    ]
    sources = {s.lower() for s in intake.data_sources}
    if any("postgres" in s or "sql" in s or "db" in s for s in sources):
        mcps.append({"name": "postgres", "provider": "Anthropic Official", "tier": "Tier 0 (Read-Only SELECT)", "why": "Analytics & pgvector retrieval without write risk"})
    if any("web" in s or "api" in s or "doc" in s for s in sources):
        mcps.append({"name": "fetch", "provider": "Anthropic Official", "tier": "Tier 0 (Untrusted Data)", "why": "Pull external API specs & regulatory bulletins"})
    if "AGENTIC" in pattern:
        mcps.append({"name": "playwright-qa", "provider": "Microsoft Official", "tier": "Tier 2 (Human-Gated)", "why": "Verify interactive Web Console & buy-in demos"})
        mcps.append({"name": "procurement-risk-agent (or domain MCP)", "provider": "Custom Domain MCP", "tier": "Tier 2 (Human-Gated)", "why": "Governed single point of access for domain triage"})
    if "OFFLINE_LLM" in pattern:
        mcps.append({"name": "enterprise-healthcare-er (or domain ER MCP)", "provider": "Custom Domain MCP", "tier": "Tier 0 (Deterministic Hot Path)", "why": "Sub-millisecond entity resolution with 0 LLM calls"})
    return mcps


def recommend_agents(pattern: str) -> dict[str, list[dict[str, str]]]:
    """Recommend both coding-time subagents and runtime domain agents."""
    coding_agents = [
        {"name": "researcher", "access": "read-only", "purpose": "Explore codebase, data profiles, and foundation MCP directories"},
        {"name": "implementer", "access": "scoped-write", "purpose": "Implement one progressive version (v0 -> v3) at a time"},
        {"name": "adversarial-reviewer", "access": "read-only", "purpose": "Red-team diffs for PII leaks, injection surfaces, and edge cases"},
        {"name": "eval-runner", "access": "eval-exec-only", "purpose": "Run make eval-check, replay-check, ablation, pass^k, and eval-trail"},
    ]
    if "OFFLINE_LLM" in pattern:
        runtime_agents = [
            {"name": "OfflineConfigCompiler (BUILD-TIME ONLY)", "access": "offline-only", "purpose": "Profile sample data, synthesize hard negatives, compile validated YAML config. NEVER called in production."}
        ]
    elif "AGENTIC" in pattern:
        runtime_agents = [
            {"name": "IntakeAndRedactionAgent", "access": "sanitize", "purpose": "Redact PII/secrets & detect prompt-injection steering"},
            {"name": "DomainSpecialistAgent", "access": "read-only tools", "purpose": "Query registries, databases, and historical ledgers"},
            {"name": "RiskAndComplianceAgent", "access": "read-only tools", "purpose": "Screen fraud, drift, sanctions, and policy limits"},
            {"name": "PolicyArbiterAgent", "access": "deterministic-guarded", "purpose": "Synthesize findings + enforce deterministic second-reading & add-back"},
            {"name": "AuditAndMemoryAgent", "access": "append-only", "purpose": "Commit SHA-256 hash-chained trace & redacted episodic memory"},
        ]
    else:
        runtime_agents = [{"name": "None (Pure Deterministic Service)", "access": "deterministic", "purpose": "No runtime LLM needed; ship clean typed code."}]
    return {"coding_time_subagents": coding_agents, "runtime_agents": runtime_agents}


def build_problem_to_harness_plan(intake: BusinessProblemIntake) -> dict[str, Any]:
    """Produce a complete Business-Problem-to-Harness blueprint."""
    rec = recommend_architecture(
        ProblemProfile(
            name=intake.project_name,
            records_per_day=intake.records_per_day,
            latency_budget_ms=intake.latency_budget_ms,
            ambiguity_level=intake.ambiguity_level,
            cost_of_false_action=intake.cost_of_false_action,
            requires_multi_tool_investigation=intake.requires_multi_tool_investigation,
        )
    )
    pattern = rec["recommended_pattern"]
    short_pattern: PatternType = (
        "offline-compiled" if "OFFLINE_LLM" in pattern else ("bounded-agentic" if "AGENTIC" in pattern else "deterministic")
    )

    buy_in_milestones = [
        {
            "when": "Pre-v0 (Discovery — 2 to 4 hrs)",
            "audience": "Ops Leads & Product",
            "artifact": "1-page SPEC.md + Error-Cost Matrix + Static HTML Mockup (zero backend)",
            "unlocks": "Stakeholder agreement on edge cases & locked config/targets.json",
        },
        {
            "when": "Post-v1 (Proof of Value — 0.5 to 1 day)",
            "audience": "VP Engineering & Business Sponsor",
            "artifact": "Interactive FastAPI Web Console (make serve-web) + 30-sec web_demo.mp4 / web_demo.gif showing v0 Baseline vs v1",
            "unlocks": "Pilot budget & shadow-mode access to real feeds",
        },
        {
            "when": "Pre-Launch (v2/v3 — 0.5 day)",
            "audience": "Legal, InfoSec, Compliance & Executive Sponsor",
            "artifact": "Launch Scorecard: McNemar p-value vs Router, 84-case Safety Ablation, pass^5 = 100%, SHA-256 Audit Chain & Rollback Plan",
            "unlocks": "Production LAUNCH approval",
        },
    ]

    iteration_playbook = [
        "v0: Run Directory Maker + Evals Maker; build deterministic baseline router; lock config/targets.json & holdout_seal.sha256.",
        "v1: Build core engine + immutable SHA-256 audit ledger; build lightweight Web Console for stakeholder buy-in.",
        "v2: Add defense-in-depth safety layers (PII redaction, second reading, add-back) + verify make ablation & make replay-check.",
        "v3: Expose unified MCP Server + API; deploy in shadow mode -> canary (5% -> 25% -> 100%); pin every human override to pinned.jsonl.",
    ]

    return {
        "project_name": intake.project_name,
        "business_pain": intake.business_pain,
        "recommended_pattern": pattern,
        "short_pattern": short_pattern,
        "rationale": rec["rationale"],
        "agents": recommend_agents(pattern),
        "recommended_mcp_servers": recommend_mcp_servers(intake, pattern),
        "buy_in_artifacts_schedule": buy_in_milestones,
        "iteration_playbook": iteration_playbook,
        "required_guardrails": rec["required_guardrails"],
    }


def bootstrap_from_wizard(intake: BusinessProblemIntake, out_dir: Path) -> dict[str, Any]:
    """Run the full wizard AND stamp out the ready-to-run project + evals + SPEC/PLAN/ADR/HANDOFF."""
    plan = build_problem_to_harness_plan(intake)
    dir_rep = create_project_directory(intake.project_name, out_dir, pattern=plan["short_pattern"], include_harnesses=True)
    ev_rep = create_eval_suite(intake.project_name, out_dir, min_accuracy=0.95)

    # Write populated SPEC.md, PLAN.md, ADR-0001.md, HANDOFF.md
    (out_dir / "SPEC.md").write_text(
        f"# SPEC.md — {intake.project_name}\n\n"
        f"- **Business Pain:** {intake.business_pain}\n"
        f"- **Scale:** {intake.records_per_day:,} records/day | {intake.latency_budget_ms} ms SLA\n"
        f"- **Recommended Pattern:** `{plan['recommended_pattern']}`\n"
        f"- **Rationale:** {plan['rationale']}\n",
        encoding="utf-8",
    )
    (out_dir / "PLAN.md").write_text(
        "# PLAN.md — Progressive Iteration Plan\n\n"
        + "\n".join(f"- [ ] {step}" for step in plan["iteration_playbook"])
        + "\n",
        encoding="utf-8",
    )
    (out_dir / "docs/ADR-0001.md").write_text(
        f"# ADR-0001: Architecture Selection for {intake.project_name}\n\n"
        f"- **Decision:** `{plan['recommended_pattern']}`\n"
        f"- **Rationale:** {plan['rationale']}\n",
        encoding="utf-8",
    )
    (out_dir / "HANDOFF.md").write_text(
        f"# HANDOFF.md — {intake.project_name}\n\n"
        "- **Current Milestone:** v0 scaffolded by Business-Problem-to-Harness Wizard\n"
        "- **Next Command:** `make test && make eval-check`\n",
        encoding="utf-8",
    )
    (out_dir / "blueprint.json").write_text(json.dumps(plan, indent=2) + "\n", encoding="utf-8")

    return {"blueprint": plan, "directory_report": dir_rep, "evals_report": ev_rep}


def prompt_interactive_intake() -> tuple[BusinessProblemIntake, Path | None]:
    """Interactive terminal Q&A mode for humans running `b2a-start` or `make start-interactive`."""
    print("=== Business-Problem-to-Harness Interactive Wizard ===")
    name = input("1. Project name [vendor-claims-triage]: ").strip() or "vendor-claims-triage"
    pain = input("2. Core business pain [High false positives & missed fraud holds]: ").strip() or "High false positives & missed fraud holds"
    vol = int(input("3. Expected records per day [3000]: ").strip() or "3000")
    lat = int(input("4. Latency budget in ms [2500]: ").strip() or "2500")
    amb = (input("5. Ambiguity level (low/medium/high) [high]: ").strip().lower() or "high")
    if amb not in {"low", "medium", "high"}:
        amb = "high"
    sources_raw = input("6. Data sources (comma-separated) [postgres,email_or_docs]: ").strip() or "postgres,email_or_docs"
    out_raw = input("7. Output directory to scaffold (leave blank for blueprint only): ").strip()
    out_dir = Path(out_raw) if out_raw else None

    intake = BusinessProblemIntake(
        project_name=name,
        business_pain=pain,
        records_per_day=vol,
        latency_budget_ms=lat,
        ambiguity_level=amb,
        data_sources=[s.strip() for s in sources_raw.split(",") if s.strip()],
    )
    return intake, out_dir


def main() -> None:
    import sys

    p = argparse.ArgumentParser(
        description="Business-Problem-to-Harness Entry Point Wizard (Terminal, Claude Code, Antigravity, Codex)."
    )
    p.add_argument("--interactive", "-i", action="store_true", help="Run interactive terminal Q&A interview.")
    p.add_argument("--name", default=None)
    p.add_argument("--pain", default="High false positives and missed fraud holds in multi-source triage.")
    p.add_argument("--records-per-day", type=int, default=3000)
    p.add_argument("--latency-ms", type=int, default=2500)
    p.add_argument("--ambiguity", choices=["low", "medium", "high"], default="high")
    p.add_argument("--out", type=Path, default=None, help="If provided, stamp out the full project directory here.")
    args = p.parse_args()

    if args.interactive or (args.name is None and sys.stdin.isatty()):
        intake, out_dir = prompt_interactive_intake()
    else:
        intake = BusinessProblemIntake(
            project_name=args.name or "vendor-claims-triage",
            business_pain=args.pain,
            records_per_day=args.records_per_day,
            latency_budget_ms=args.latency_ms,
            ambiguity_level=args.ambiguity,
        )
        out_dir = args.out

    if out_dir:
        res = bootstrap_from_wizard(intake, out_dir)
        print(
            f"Bootstrapped '{intake.project_name}' -> {out_dir} "
            f"({res['directory_report']['files_created']} repo files + {res['evals_report']['files_created']} eval files)"
        )
    else:
        plan = build_problem_to_harness_plan(intake)
        print(json.dumps(plan, indent=2))


if __name__ == "__main__":
    main()
