"""Tests for business-problems-to-agents harness validator and architecture scorer."""

from __future__ import annotations

from pathlib import Path

from b2a.harness_validator import ProblemProfile, recommend_architecture, validate_boss_harness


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


def test_boss_harnesses_complete() -> None:
    res = validate_boss_harness(Path("."))
    assert res["all_passed"] is True
    assert res["passed"] == res["total"]
