"""Tests for business-problems-to-agents harness validator and architecture scorer."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from fastapi.testclient import TestClient

from b2a.directory_maker import create_project_directory
from b2a.evals_maker import create_eval_suite
from b2a.harness_compiler import compile_all_harnesses
from b2a.harness_validator import ProblemProfile, recommend_architecture, validate_agent_harness
from b2a.install_harness import install_harness
from b2a.mcp_registry import search_mcp_directory, sync_mcp_registry
from b2a.memory_store import LongTermMemoryStore
from b2a.web_app import app
from b2a.wizard import BusinessProblemIntake, bootstrap_from_wizard


def test_architecture_recommendations() -> None:
    er_rec = recommend_architecture(
        ProblemProfile("100M Healthcare EMPI", 10_000_000, 20, "medium", "catastrophic", False)
    )
    assert er_rec["recommended_pattern"] == "OFFLINE_LLM_COMPILED_DETERMINISTIC_HOT_PATH"

    proc_rec = recommend_architecture(
        ProblemProfile("B2B Procurement Triage", 2_000, 2500, "high", "catastrophic", True)
    )
    assert proc_rec["recommended_pattern"] == "BOUNDED_AGENTIC_WITH_DETERMINISTIC_SAFETY_LAYERS"

    simple_rec = recommend_architecture(
        ProblemProfile("CSV Converter", 100, 100, "low", "low", False)
    )
    assert simple_rec["recommended_pattern"] == "PURE_DETERMINISTIC_SOFTWARE"


def test_agent_harnesses_complete() -> None:
    manifest = compile_all_harnesses(Path("."))
    assert len(manifest["compiled_files"]) >= 12
    res = validate_agent_harness(Path("."))
    assert res["all_passed"] is True
    assert res["checks"]["semantic_parity_with_harness_yaml"] is True
    assert res["passed"] == res["total"] == 42


def test_wizard_entry_point_end_to_end(tmp_path: Path) -> None:
    intake = BusinessProblemIntake(
        project_name="fraud-wire-triage",
        business_pain="High BEC fraud risk with 90% false positives on legacy router.",
        records_per_day=4000,
        latency_budget_ms=2000,
        ambiguity_level="high",
    )
    out = bootstrap_from_wizard(intake, tmp_path / "fraud-wire-triage")
    bp = out["blueprint"]
    assert bp["recommended_pattern"] == "BOUNDED_AGENTIC_WITH_DETERMINISTIC_SAFETY_LAYERS"
    assert len(bp["recommended_mcp_servers"]) >= 4
    assert len(bp["buy_in_artifacts_schedule"]) == 3
    assert (tmp_path / "fraud-wire-triage/SPEC.md").exists()
    assert (tmp_path / "fraud-wire-triage/PLAN.md").exists()
    assert (tmp_path / "fraud-wire-triage/HANDOFF.md").exists()
    assert (tmp_path / "fraud-wire-triage/.claude/agents/adversarial-reviewer.md").exists()
    assert (tmp_path / "fraud-wire-triage/.github/workflows/eval-gate.yml").exists()
    assert (tmp_path / "fraud-wire-triage/.claude/commands/start-business-problem.md").exists()


def test_mcp_registry_sync_and_search(tmp_path: Path) -> None:
    cache = tmp_path / "mcp_cache.json"
    res = sync_mcp_registry(cache_path=cache, allow_network=False)
    assert cache.exists()
    assert res["total_servers"] >= 8
    hits = search_mcp_directory(["postgres", "github"], cache_path=cache)
    assert len(hits) >= 2


def test_one_command_installer_for_all_tools(tmp_path: Path) -> None:
    target = tmp_path / "existing-repo"
    target.mkdir()
    rep = install_harness(tool="all", target=target, global_install=False, dry_run=False)
    assert rep["files_installed"] >= 20
    assert (target / "GEMINI.md").exists()
    assert (target / ".agent/skills/business-problem-wizard/SKILL.md").exists()
    assert (target / "CLAUDE.md").exists()
    assert (target / ".claude/commands/start-business-problem.md").exists()
    assert (target / ".claude/agents/adversarial-reviewer.md").exists()
    assert (target / "AGENTS.md").exists()
    assert (target / "codex_verify.sh").exists()
    assert (target / "start_problem.sh").exists()
    assert (target / "harnesses/templates/CONTRACT.yaml").exists()


def test_safe_non_destructive_skip_merge_and_adopt(tmp_path: Path) -> None:
    import json as _json

    (tmp_path / "CLAUDE.md").write_text("# My Existing Project Rules\nDo not delete this line.\n", encoding="utf-8")
    (tmp_path / ".claude").mkdir(parents=True)
    (tmp_path / ".claude/settings.json").write_text(
        '{"customUserSetting": true, "permissions": {"deny": ["Read(**/secrets/**)"]}}\n',
        encoding="utf-8",
    )

    # 1. ADOPT mode: keeps existing harness completely untouched
    adopted = install_harness(tool="claude-code", target=tmp_path, mode="adopt")
    assert adopted["existing_harness"]["has_existing_harness"] is True
    assert adopted["files_installed"] == 0
    assert (tmp_path / "CLAUDE.md").read_text(encoding="utf-8").startswith("# My Existing Project Rules")

    # 2. SKIP mode (default): skips existing files, installs only missing ones
    skipped = install_harness(tool="claude-code", target=tmp_path, mode="skip")
    assert skipped["files_skipped"] >= 2
    assert "Do not delete this line." in (tmp_path / "CLAUDE.md").read_text(encoding="utf-8")
    assert "BEGIN:HARNESS-ENGINEERING-V3" not in (tmp_path / "CLAUDE.md").read_text(encoding="utf-8")

    # 3. MERGE mode: backs up existing files, adds idempotent marker block & deep-merges JSON
    merged = install_harness(tool="claude-code", target=tmp_path, mode="merge")
    assert merged["files_merged"] >= 2
    assert merged["backups_created"] >= 2
    claude_txt = (tmp_path / "CLAUDE.md").read_text(encoding="utf-8")
    assert "Do not delete this line." in claude_txt
    assert "BEGIN:HARNESS-ENGINEERING-V3" in claude_txt
    merged_json = _json.loads((tmp_path / ".claude/settings.json").read_text(encoding="utf-8"))
    assert merged_json["customUserSetting"] is True
    assert "Read(**/secrets/**)" in merged_json["permissions"]["deny"]
    assert "Read(**/.env)" in merged_json["permissions"]["deny"]

    # Re-running merge is idempotent (exactly 1 managed block)
    install_harness(tool="claude-code", target=tmp_path, mode="merge")
    assert (tmp_path / "CLAUDE.md").read_text(encoding="utf-8").count("BEGIN:HARNESS-ENGINEERING-V3") == 1

    # 4. Layered + custom "more local" subdirectory tiers
    layered = install_harness(tool="all", target=tmp_path / "layered-repo", tier="layered", personal_override=True)
    assert layered["tier"] == "layered"
    assert (tmp_path / "layered-repo/src/CLAUDE.md").exists()
    assert (tmp_path / "layered-repo/evals/GEMINI.md").exists()
    assert (tmp_path / "layered-repo/config/AGENTS.md").exists()
    assert (tmp_path / "layered-repo/CLAUDE.local.md").exists()
    assert (tmp_path / "layered-repo/AGENTS.override.md").exists()

    custom_sub = install_harness(
        tool="all",
        target=tmp_path / "layered-repo",
        tier="subdir",
        subdir="services/payments",
        subdir_rule="Require idempotency keys on every charge.",
    )
    assert custom_sub["files_installed"] == 3
    assert "idempotency keys" in (tmp_path / "layered-repo/services/payments/AGENTS.md").read_text(encoding="utf-8")


def test_directory_maker_and_evals_maker_end_to_end(tmp_path: Path) -> None:
    proj_dir = tmp_path / "claims-triage"
    dir_rep = create_project_directory("claims-triage", proj_dir, pattern="bounded-agentic")
    assert dir_rep["files_created"] >= 14
    assert (proj_dir / "GEMINI.md").exists()
    assert (proj_dir / "CLAUDE.md").exists()
    assert (proj_dir / "AGENTS.md").exists()

    ev_rep = create_eval_suite("claims-triage", proj_dir, min_accuracy=0.95)
    assert ev_rep["files_created"] >= 7
    assert (proj_dir / "config/targets.json").exists()
    assert (proj_dir / "evals/suites/holdout_seal.sha256").exists()

    # Execute generated evals/runner.py directly
    proc = subprocess.run(
        [sys.executable, "evals/runner.py", "--mode", "eval-check"],
        cwd=proj_dir,
        capture_output=True,
        text=True,
        check=True,
    )
    assert "Holdout Seal Valid: True" in proc.stdout


def test_long_term_memory_and_web_ui(tmp_path: Path) -> None:
    mem = LongTermMemoryStore(tmp_path / "mem.sqlite")
    saved = mem.remember("V-1", "Blocked BEC wire to ACCT-99887766 for Summit Medical.", ["bec"])
    assert "[BANK_REDACTED]" in saved["content"]
    hits = mem.recall("Summit")
    assert len(hits) == 1

    client = TestClient(app)
    ui = client.get("/")
    assert ui.status_code == 200
    assert "Architecture &amp; Agent Harness Studio" in ui.text
    h = client.get("/api/harnesses")
    assert h.status_code == 200
    assert h.json()["validation"]["all_passed"] is True
