# Business Problems to Agents: Playbook, Cookbook & Production Agent Harnesses

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Harnesses: Antigravity · Claude Code · Codex](https://img.shields.io/badge/harnesses-Antigravity_%7C_Claude_Code_%7C_Codex-blueviolet.svg)](#production-agent-harnesses)
[![Methodology: Pre-Registered Evals](https://img.shields.io/badge/evals-replay_%2B_ablation_%2B_pass%5Ek-orange.svg)](#the-three-repo-blueprint)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

> **How to actually build production software with LLMs:** Know when **NOT** to put an agent in production (100M+ Healthcare Entity Resolution), know when **TO** use a bounded agent (B2B Procurement Risk Triage), enforce **decision-grade experimental evals** (replay, safety ablation, `pass^k`, hash-chained audit trails), and lock every discipline into a **Production Agent Harness** for **Google Antigravity**, **Claude Code**, and **OpenAI Codex**.

---

## Live Usage Demos

### 1. Interactive Web Studio (`make serve-web` → `http://127.0.0.1:8002`)

![Business Problems to Agents Web Interface Demo](assets/web_demo.gif)

> Full HD Web UI recording: [`assets/web_demo.mp4`](assets/web_demo.mp4)

### 2. CLI Architecture Scorer & 19-Check Harness Validator (`make demo-triage && make validate-harnesses`)

![Business Problems to Agents CLI Demo](assets/demo.gif)

> Full HD CLI recording: [`assets/demo.mp4`](assets/demo.mp4)

---

## The Process & Three-Repo Blueprint

Start **here** with the end-to-end engineering process, then move into the matching reference implementation repository based on your workload's throughput, latency, and ambiguity profile:

```mermaid
flowchart TB
    S1["Step 1: Gather Business Problem & Edge Cases\nError-cost asymmetry · Real failure taxonomy"] --> S2["Step 2: Score & Classify Architecture\nmake demo-triage · docs/01-business-problem-to-architecture.md"]
    S2 --> S3["Step 3: Lock Pre-Registered Targets & Agent Harness\ntargets.json · GEMINI.md · CLAUDE.md · AGENTS.md · Skills & Hooks"]
    S3 --> S4["Step 4: Progressive Build (v0 -> v3) & Experimental Evals\nMcNemar Baseline · Replay · 84-Case Ablation · pass^k · Hash-Chained Audit"]

    S4 -->|"High-Throughput / Low-Latency (100M+ Scale)\nOffline LLM Config Compiler -> 0 LLM Calls in Prod"| R1["Move to Repo 1:\nenterprise-er-and-agentic-decisions\nHealthcare FEBRL ER + REST API + MCP"]
    S4 -->|"High-Ambiguity / High-Stakes Decisions\nBounded 5-Agent Orchestrator + Defense-in-Depth"| R2["Move to Repo 2:\nagentic-blueprint\nB2B Procurement Risk Agent + Evals + MCP"]
    S4 -->|"Need Custom / Distilled Open-Weight Models\nPre-training -> SFT -> RLHF -> LoRA/DPO -> Distillation -> GRPO"| R4["Move to Companion Repo:\nllm-training-handbook\nApple Silicon MPS / CUDA / CPU PyTorch"]
```

### Move to the Reference Repositories

| Step / Workload | Target Repository | What You Get |
| :--- | :--- | :--- |
| **Start Here (Process & Harnesses)** | **[`gafergus/business-problems-to-agents`](https://github.com/gafergus/business-problems-to-agents)** *(this repo)* | Architecture decision scorer, progressive `v0 → v3` cookbook, Production Agent Harnesses (`GEMINI.md`, `CLAUDE.md`, `AGENTS.md`, Skills, Hooks, MCP catalog, SQLite FTS5 long-term storage), Web Studio |
| **Path A: 100M+ Non-Agentic Hot Path** | **[`gafergus/enterprise-er-and-agentic-decisions`](https://github.com/gafergus/enterprise-er-and-agentic-decisions)** | Healthcare FEBRL Patient EMPI, Offline LLM Config Compiler (`er_config.yaml`), 3-engine scorer (Rules + Fuzzy + Fellegi–Sunter), constrained clustering, Web UI, FastAPI REST API & MCP Server |
| **Path B: Auditable Multi-Agent Decisions** | **[`gafergus/agentic-blueprint`](https://github.com/gafergus/agentic-blueprint)** | 5-Agent B2B Procurement Risk Orchestrator, SHA-256 hash-chained audit ledger, 4-suite experimental evals (McNemar, Replay, 84-case Ablation, `pass^5`), 7-phase Production Change Control guide, Web UI & MCP Server |
| **Path C: Custom Model Training & Distillation** | **[`gafergus/llm-training-handbook`](https://github.com/gafergus/llm-training-handbook)** | Complete academic monograph & runnable PyTorch pipeline from Pre-training through SFT, RLHF (PPO), LoRA/DPO, Knowledge Distillation, RFT/RLOO, and GRPO |

---

## Production Agent Harnesses (Copy-Paste Ready)

Encode eval-first engineering, sealed hold-outs, replay verification, and safety gates directly into your coding agent so discipline is **automatic**:

| Agent | Included Harness Files | Key Guardrails |
| :--- | :--- | :--- |
| **Gemini CLI / Antigravity** | [`harnesses/gemini/GEMINI.md`](harnesses/gemini/GEMINI.md)<br>[`harnesses/antigravity/.agent/rules/eval-first-engineering.md`](harnesses/antigravity/.agent/rules/eval-first-engineering.md)<br>4 Skills (`progressive-eval-workflow`, `architecture-triage`, `production-change-control`, `long-term-memory-ops`)<br>2 Hooks (`pre_commit_eval_gate.sh`, `pii_log_scanner_hook.py`) | Always-on eval rules, skills, PII/eval hooks, MCP wiring |
| **Claude Code** | [`harnesses/claude-code/CLAUDE.md`](harnesses/claude-code/CLAUDE.md)<br>[`harnesses/claude-code/.claude/settings.json`](harnesses/claude-code/.claude/settings.json)<br>[`harnesses/claude-code/.claude/commands/run-eval-gate.md`](harnesses/claude-code/.claude/commands/run-eval-gate.md) | Sealed hold-out read-deny permissions, `PreToolUse` bash guard, `Stop` hook running `make test && make eval-check` |
| **OpenAI Codex** | [`harnesses/codex/AGENTS.md`](harnesses/codex/AGENTS.md)<br>[`harnesses/codex/codex_verify.sh`](harnesses/codex/codex_verify.sh) | Strict `AGENTS.md` operating rules + deterministic exit-0 verification script |
| **Shared Sub-Files & Storage** | [`harnesses/shared/USEFUL_MCP_SERVERS.md`](harnesses/shared/USEFUL_MCP_SERVERS.md) + [`mcp_catalog.json`](harnesses/shared/mcp_catalog.json)<br>[`harnesses/shared/LONG_TERM_STORAGE.md`](harnesses/shared/LONG_TERM_STORAGE.md) + [`src/b2a/memory_store.py`](src/b2a/memory_store.py)<br>[`harnesses/shared/SUBAGENT_ROLES.md`](harnesses/shared/SUBAGENT_ROLES.md) · [`PRODUCTION_CHANGE_CHECKLIST.md`](harnesses/shared/PRODUCTION_CHANGE_CHECKLIST.md) | Curated general-purpose MCP servers, SQLite FTS5 / `pgvector` long-term memory, subagent contracts |

See [`harnesses/COMPARISON.md`](harnesses/COMPARISON.md) for the full side-by-side mapping.

---

## Playbook & Progressive Cookbook

1. **[01 — Business Problem to Architecture](docs/01-business-problem-to-architecture.md)** — Deterministic vs. Offline LLM Compiler vs. Bounded Agentic decision framework.
2. **[02 — Experimental Eval Playbook](docs/02-experimental-eval-playbook.md)** — Pre-registered targets, 4 suites, McNemar baselines, zero-model replay, 84-case safety ablation, `pass^k`, and hash-chained audit trails.
3. **[03 — Progressive Improvement Cookbook (`v0` → `v3`)](docs/03-progressive-improvement-cookbook.md)** — One-change-at-a-time shipping guide.
4. **[04 — The Directory Maker & The Evals Maker](docs/04-directory-and-evals-makers.md)** — One-command generators (`b2a.directory_maker` & `b2a.evals_maker`) + skills that stamp out a governed repo and a SHA-256 sealed 4-suite eval harness for any new project.

---

## Interactive Jupyter Notebooks

- [`notebooks/01_architecture_decision_workshop.ipynb`](notebooks/01_architecture_decision_workshop.ipynb) — Score your own business problem and get an architecture & guardrail recommendation.
- [`notebooks/02_agent_harness_quickstart.ipynb`](notebooks/02_agent_harness_quickstart.ipynb) — Validate and inspect the Antigravity, Claude Code, and Codex harness templates.

---

## Quickstart

```bash
git clone https://github.com/gafergus/business-problems-to-agents.git
cd business-problems-to-agents
uv venv && source .venv/bin/activate
uv pip install -e ".[notebooks,dev]"

# 1. Start from a business problem -> full blueprint (agents, MCPs, buy-in artifacts, iteration plan)
make start

# 2. Compile synced GEMINI.md, CLAUDE.md, AGENTS.md, hooks & subagents from config/harness.yaml
make compile-harness

# 3. Run the 38-check Semantic Parity Harness Doctor
make validate-harnesses

# 4. Launch the Interactive Web Studio (http://127.0.0.1:8002)
make serve-web

# 5. Run pytest
make test
```

---

## Companion Repositories

1. **[`enterprise-er-and-agentic-decisions`](https://github.com/gafergus/enterprise-er-and-agentic-decisions)** — High-throughput non-agentic Healthcare ER (FEBRL) + Offline LLM Config Compiler + REST API & MCP.
2. **[`agentic-blueprint`](https://github.com/gafergus/agentic-blueprint)** — Auditable, configurable Agentic B2B Procurement Risk System with Pre-Registered Evals, Replay, Ablation, `pass^k`, and MCP.

---

## License

MIT License — Copyright (c) 2026 Glen Ferguson.
