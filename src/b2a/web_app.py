"""Interactive Web Interface for Business-Problems-to-Agents (Scorer, Agent Harnesses & Memory)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from b2a.harness_validator import ProblemProfile, recommend_architecture, validate_agent_harness
from b2a.memory_store import LongTermMemoryStore
from b2a.wizard import BusinessProblemIntake, build_problem_to_harness_plan


app = FastAPI(title="Business Problems to Agents — Architecture & Agent Harness Studio", version="2.0.0")

_UI_PATH = Path(__file__).with_name("web_ui.html")
_REPO_ROOT = Path(__file__).resolve().parents[2]
_MEMORY = LongTermMemoryStore(_REPO_ROOT / "runs/web_long_term_memory.sqlite")

# Seed initial helpful episodic memories if empty
if not _MEMORY.recall("healthcare", limit=1):
    _MEMORY.remember("EMPI-000001", "Healthcare EMPI at 100M+ scale uses offline LLM config compiler and zero LLM calls on hot path.", ["architecture", "healthcare", "er"], "seed-1")
    _MEMORY.remember("V-1004", "Vostok Maritime Holdings flagged on sanctions watchlist; mandatory HOLD_INVOICE_RISK enforced via add-back.", ["procurement", "sanctions", "audit"], "seed-2")

HARNESS_FILES: dict[str, str] = {
    "config/harness.yaml (Single Source of Truth)": "config/harness.yaml",
    "GEMINI.md (Compiled — Gemini / Antigravity)": "harnesses/gemini/GEMINI.md",
    "CLAUDE.md (Compiled — Claude Code)": "harnesses/claude-code/CLAUDE.md",
    "AGENTS.md (Compiled — OpenAI Codex)": "harnesses/codex/AGENTS.md",
    "Claude Code Hooks (Compiled settings.json)": "harnesses/claude-code/.claude/settings.json",
    "MCP Discovery & Wiring Skill": "harnesses/antigravity/.agent/skills/mcp-discovery-and-wiring/SKILL.md",
    "Useful MCP Servers Catalog": "harnesses/shared/USEFUL_MCP_SERVERS.md",
    "Stakeholder Buy-In Artifacts Guide": "harnesses/shared/BUY_IN_ARTIFACTS_GUIDE.md",
    "Long-Term Storage Blueprint": "harnesses/shared/LONG_TERM_STORAGE.md",
    "Production Change Checklist": "harnesses/shared/PRODUCTION_CHANGE_CHECKLIST.md",
    "Side-by-Side Comparison Matrix": "harnesses/COMPARISON.md",
}


class ProblemIn(BaseModel):
    name: str
    records_per_day: int
    latency_budget_ms: int
    ambiguity_level: str = "high"
    cost_of_false_action: str = "catastrophic"
    requires_multi_tool_investigation: bool = True


class MemoryIn(BaseModel):
    entity_id: str
    content: str
    tags: list[str] = []


@app.get("/", response_class=HTMLResponse)
def web_ui() -> HTMLResponse:
    return HTMLResponse(_UI_PATH.read_text(encoding="utf-8"))


@app.get("/health")
def health() -> dict[str, Any]:
    return {"status": "ok", "harness_validation": validate_agent_harness(_REPO_ROOT)}


@app.post("/api/score-problem")
def score_problem(p: ProblemIn) -> dict[str, Any]:
    return recommend_architecture(ProblemProfile(**p.model_dump()))


@app.post("/api/wizard-blueprint")
def wizard_blueprint(p: ProblemIn) -> dict[str, Any]:
    intake = BusinessProblemIntake(
        project_name=p.name,
        business_pain=f"Operational triage & automation for {p.name}",
        records_per_day=p.records_per_day,
        latency_budget_ms=p.latency_budget_ms,
        ambiguity_level=p.ambiguity_level,
        cost_of_false_action=p.cost_of_false_action,
        requires_multi_tool_investigation=p.requires_multi_tool_investigation,
    )
    return build_problem_to_harness_plan(intake)


@app.get("/api/harnesses")
def list_harnesses() -> dict[str, Any]:
    return {"files": list(HARNESS_FILES.keys()), "validation": validate_agent_harness(_REPO_ROOT)}


@app.get("/api/harness-file")
def read_harness_file(name: str) -> dict[str, Any]:
    rel = HARNESS_FILES.get(name)
    if not rel:
        raise HTTPException(status_code=404, detail=f"Unknown harness file: {name}")
    path = _REPO_ROOT / rel
    return {"name": name, "path": rel, "content": path.read_text(encoding="utf-8")}


@app.post("/api/memory/remember")
def api_remember(m: MemoryIn) -> dict[str, Any]:
    return _MEMORY.remember(m.entity_id, m.content, tags=m.tags)


@app.get("/api/memory/recall")
def api_recall(q: str) -> dict[str, Any]:
    return {"query": q, "results": _MEMORY.recall(q, limit=6)}
