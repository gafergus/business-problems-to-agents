# Business Problems to Agents: Playbook, Cookbook & Production Agent Harnesses

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Harnesses: Antigravity · Claude Code · Codex](https://img.shields.io/badge/harnesses-Antigravity_%7C_Claude_Code_%7C_Codex-blueviolet.svg)](#production-agent-harnesses)
[![Methodology: Pre-Registered Evals](https://img.shields.io/badge/evals-replay_%2B_ablation_%2B_pass%5Ek-orange.svg)](#the-three-repo-blueprint)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

> **100% Standalone & Domain-Agnostic Project & Agent Harness Maker:** This repository is a completely standalone tool for turning *any* business problem into a governed software architecture, project directory, 4-suite eval harness, and synced **Production Agent Harness** (`GEMINI.md`, `CLAUDE.md`, `AGENTS.md`, Skills, Hooks, MCP catalog, and SQLite FTS5 long-term memory) for **Google Antigravity**, **Claude Code**, and **OpenAI Codex**. It has **zero dependency** on any other repository; any sample problem profiles or fixtures included here are **strictly for testing and demonstration**.

---

## Live Usage Demos

### 1. Working Inside Google Antigravity (`business-problem-wizard` + `mcp-discovery-and-wiring` + `evals-maker`)

![Google Antigravity Workflow Demo](assets/antigravity_demo.gif)

> Full HD Antigravity session recording: [`assets/antigravity_demo.mp4`](assets/antigravity_demo.mp4)

### 2. Interactive Web Studio (`make serve-web` → `http://127.0.0.1:8002`)

![Business Problems to Agents Web Interface Demo](assets/web_demo.gif)

> Full HD Web UI recording: [`assets/web_demo.mp4`](assets/web_demo.mp4)

### 3. CLI Architecture Scorer & Harness Doctor (`make demo-triage && make validate-harnesses`)

![Business Problems to Agents CLI Demo](assets/demo.gif)

> Full HD CLI recording: [`assets/demo.mp4`](assets/demo.mp4)

---

## The Engineering Process (and Optional Reference Implementations)

Use this repository **standalone** for any business problem in any domain. The companion repositories below are **optional, independent reference examples** illustrating how the resulting architecture patterns look on public/synthetic test datasets:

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

## Simple 1-Command Install (Antigravity, Claude Code & Codex)

Install the package once, then drop the Production Agent Harness into **any existing repo** or **globally into your user config** with a single `b2a-install` command:

```bash
# 1. Install the CLI tools (`b2a-install`, `b2a-start`, `b2a-sync-mcp`)
pip install "git+https://github.com/gafergus/business-problems-to-agents.git"
# (Or locally: git clone https://github.com/gafergus/business-problems-to-agents.git && cd business-problems-to-agents && pip install -e .)
```

### Option A: Safe Install Into Any Existing Repo (Never Messes Up Existing Harnesses)
```bash
# Default (--mode skip): adds ONLY missing harness files; existing GEMINI.md/CLAUDE.md/AGENTS.md stay untouched
b2a-install --tool all --target /path/to/your-repo

# Safe non-destructive merge (--mode merge): backs up to .harness-backup/, appends idempotent marker
# blocks to existing Markdown files, and deep-merges JSON hooks/MCPs without deleting your settings
b2a-install --tool all --target /path/to/your-repo --mode merge

# Use your existing harness untouched (--mode adopt): inspects what you already have with zero writes
b2a-install --tool all --target /path/to/your-repo --mode adopt

# Preview any mode first with zero writes:
b2a-install --tool all --target /path/to/your-repo --mode merge --dry-run
```

### Option B: Full 3-Tier Layered & Subdirectory ("More Local") Installs
All three tools support layered precedence (**System/Enterprise → User Global `~/` → Repo Local `<repo>/` → Subdirectory `<repo>/<subdir>/`**):

```bash
# Tier 1 — User Global (~/.gemini, ~/.claude, ~/.codex)
b2a-install --tool all --tier global --mode merge

# Tier 2 + 3 — Layered (Repo Local + src/, evals/, config/ subdirs + gitignored CLAUDE.local.md / AGENTS.override.md)
b2a-install --tool all --target /path/to/your-repo --tier layered --personal-override --mode merge

# Tier 3 — Custom "More Local" subdirectory rule
b2a-install --tool all --target /path/to/your-repo --tier subdir --subdir services/payments \
  --subdir-rule "Never log raw PAN/CVV; require idempotency keys on all charges."
```

> Want *only* the standalone lightweight harness installer without the architecture scorer or notebooks? Use **[`gafergus/agent-harness-kit`](https://github.com/gafergus/agent-harness-kit)** (`harness-kit`).

---

## How to Call the Entry Point (Terminal, Claude Code, Antigravity/Gemini & Codex)

Whether you are working directly in a terminal or inside a coding agent session, start every new business problem through the **Business-Problem-to-Harness Wizard**. It interviews you about the problem, queries the **Live Foundation MCP Directory**, selects the architecture & agents, maps when to build stakeholder buy-in artifacts/webpages, and stamps out the complete governed repository (including CI, 4-suite evals, and synced harnesses).

| Where You Are | How to Call It | What It Does |
| :--- | :--- | :--- |
| **Interactive Terminal** | `b2a-start` *(or `make start-interactive`)* | Runs a 7-question terminal Q&A interview; prints the tailored blueprint or scaffolds the full project directory |
| **Non-Interactive CLI** | `b2a-start --name claims-triage --pain "BEC fraud" --records-per-day 3000 --latency-ms 2500 --ambiguity high --out ./claims-triage` | Stamps out the full repo + `SPEC.md`, `PLAN.md`, `ADR-0001.md`, `HANDOFF.md`, 4-suite evals, and `.github/workflows/eval-gate.yml` |
| **Claude Code Session** | `/start-business-problem` *(defined in [`.claude/commands/start-business-problem.md`](harnesses/claude-code/.claude/commands/start-business-problem.md))* | Interviews you in chat, searches the MCP directory, runs `b2a.wizard`, and walks you through the buy-in & `v0 → v3` plan |
| **Google Antigravity / Gemini CLI** | Ask the agent to run the **`business-problem-wizard`** skill ([`SKILL.md`](harnesses/antigravity/.agent/skills/business-problem-wizard/SKILL.md)) | Follows the structured 5-input intake, syncs official MCPs with Tier 0/1/2 permissions, and scaffolds the workspace |
| **OpenAI Codex Session** | `./harnesses/codex/start_problem.sh --name <project> --out <dir>` | Executes the wizard directly inside Codex's sandboxed shell |
| **Interactive Web Studio** | `make serve-web` → open `http://127.0.0.1:8002` | Browser-based Architecture Scorer, Harness Browser, and SQLite FTS5 Long-Term Memory tester |

---

## Single Source of Truth, Live MCP Sync & CI Eval-Gate

### 1. Single-Source-of-Truth Harness Compiler (`config/harness.yaml`)
Edit rules, anti-doom-loop budgets (`max_consecutive_test_failures_before_rca: 3`), Tier 0/1/2 permissions, subagent isolation contracts, and hooks **once** in [`config/harness.yaml`](config/harness.yaml), then compile synced outputs for all four tools:

```bash
make compile-harness       # Compiles 13 synced v3.0 files + harnesses/compiled_manifest.json
make validate-harnesses    # Runs the 42-check Harness Doctor (including SHA-256 semantic parity & v3.0 templates)
```

> **v3.0 Harness Engineering Upgrades:** Includes machine-readable [`CONTRACT.yaml`](harnesses/templates/CONTRACT.yaml) (requirements vs. hypotheses + 4 explicit terminal states: `SUCCESS | BLOCKED | BUDGET_EXHAUSTED | STALLED`), [`TASK_STATE.yaml`](harnesses/templates/TASK_STATE.yaml) (tracks **rejected hypotheses + evidence**), [`HANDOFF_PACKAGE.yaml`](harnesses/templates/HANDOFF_PACKAGE.yaml), [`REJECTION_RETURN.yaml`](harnesses/templates/REJECTION_RETURN.yaml), structured tool-failure taxonomy (`environment_failure` vs. `application_failure`), Tier-2 reconciliation recovery, Approval Packets, rule provenance/pruning, and `scope` / `provenance` / `expires_at` TTL in [`memory_store.py`](src/b2a/memory_store.py).

### 2. Live Official Foundation MCP Directory Sync
Pull the latest servers live from the official Model Context Protocol Registry (`https://registry.modelcontextprotocol.io/v0/servers`), merge with curated foundation servers, and assign Tier 0 (Read-Only) / Tier 1 (Scoped Local Write) / Tier 2 (Human-Gated) classifications:

```bash
b2a-sync-mcp                                        # or: make sync-mcp-registry
python -m b2a.mcp_registry --search postgres github # Search cached directory by keyword
```

### 3. Directory Maker, Evals Maker & Automated GitHub Actions CI Gate
Stamp out a governed project, a SHA-256 sealed 4-suite eval harness, and [`.github/workflows/eval-gate.yml`](.github/workflows/eval-gate.yml) (which runs `pytest`, Harness Doctor, and `evals/runner.py --mode eval-check` on every PR):

```bash
python -m b2a.directory_maker --name claims-adjudication --pattern bounded-agentic --out ./claims-adjudication
python -m b2a.evals_maker --domain claims-adjudication --out ./claims-adjudication --min-accuracy 0.95
```

---

## Production Agent Harnesses (All 10 Pillars — Copy-Paste Ready)

Encode eval-first engineering, sealed hold-outs, replay verification, anti-doom-loop budgets, and safety gates directly into your coding agent so discipline is **automatic**:

| Agent / Layer | Included Harness Files | Key Guardrails |
| :--- | :--- | :--- |
| **Single Source of Truth** | [`config/harness.yaml`](config/harness.yaml) → [`src/b2a/harness_compiler.py`](src/b2a/harness_compiler.py)<br>[`harnesses/compiled_manifest.json`](harnesses/compiled_manifest.json) | Compiles drift-free configs for every tool; verified by 38-check Semantic Parity Harness Doctor |
| **Gemini CLI / Antigravity** | [`harnesses/gemini/GEMINI.md`](harnesses/gemini/GEMINI.md)<br>[`harnesses/antigravity/.agent/rules/eval-first-engineering.md`](harnesses/antigravity/.agent/rules/eval-first-engineering.md)<br>**12 Skills** (`business-problem-wizard`, `mcp-discovery-and-wiring`, `directory-maker`, `evals-maker`, `progressive-eval-workflow`, `architecture-triage`, `production-change-control`, `long-term-memory-ops`, `debugging-root-cause`, `pr-review-security-audit`, `prompt-schema-migration`, `incident-to-pinned-eval`)<br>**4 Hooks** (`pre_commit_eval_gate.sh`, `pii_log_scanner_hook.py`, `destructive_and_holdout_guard.py`, `session_context_injector.py`) | Always-on eval rules, full hook lifecycle (`PreToolUse`, `PostToolUse`, `SessionStart`, `Stop`), MCP discovery & wiring |
| **Claude Code** | [`harnesses/claude-code/CLAUDE.md`](harnesses/claude-code/CLAUDE.md)<br>[`harnesses/claude-code/.claude/settings.json`](harnesses/claude-code/.claude/settings.json)<br>Slash commands: [`/start-business-problem`](harnesses/claude-code/.claude/commands/start-business-problem.md), [`/run-eval-gate`](harnesses/claude-code/.claude/commands/run-eval-gate.md)<br>**4 Isolated Subagents:** `researcher`, `implementer`, `adversarial-reviewer`, `eval-runner` | Sealed hold-out & `.env` read-deny, `PreToolUse` destructive guard, `PostToolUse` PII scan, `Stop` eval gate, isolated subagents |
| **OpenAI Codex** | [`harnesses/codex/AGENTS.md`](harnesses/codex/AGENTS.md)<br>[`harnesses/codex/start_problem.sh`](harnesses/codex/start_problem.sh) · [`harnesses/codex/codex_verify.sh`](harnesses/codex/codex_verify.sh) | Strict `AGENTS.md` operating rules, wizard launcher, deterministic exit-0 verification gate |
| **Templates, Buy-In & Storage** | [`SPEC.md`](harnesses/templates/SPEC.md) · [`PLAN.md`](harnesses/templates/PLAN.md) · [`ADR_0001.md`](harnesses/templates/ADR_0001.md) · [`HANDOFF.md`](harnesses/templates/HANDOFF.md) · Scoped `RULES.md`<br>[`BUY_IN_ARTIFACTS_GUIDE.md`](harnesses/shared/BUY_IN_ARTIFACTS_GUIDE.md) · [`USEFUL_MCP_SERVERS.md`](harnesses/shared/USEFUL_MCP_SERVERS.md) · [`LONG_TERM_STORAGE.md`](harnesses/shared/LONG_TERM_STORAGE.md) + [`src/b2a/memory_store.py`](src/b2a/memory_store.py) | Stakeholder buy-in timing (Pre-`v0`, Post-`v1`, Pre-Launch), live MCP catalog, SQLite FTS5 long-term memory, GitHub Actions CI gate |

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
