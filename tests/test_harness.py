"""Tests for business-problems-to-agents harness validator and architecture scorer."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from fastapi.testclient import TestClient

from b2a.directory_maker import create_project_directory
from b2a.evals_maker import create_eval_suite
from b2a.harness_validator import ProblemProfile, recommend_architecture, validate_agent_harness
from b2a.memory_store import LongTermMemoryStore
from b2a.web_app import app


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
    res = validate_agent_harness(Path("."))
    assert res["all_passed"] is True
    assert res["passed"] == res["total"] == 21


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
