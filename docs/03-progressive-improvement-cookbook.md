# 3. Progressive Improvement Cookbook (`v0` → `v1` → `v2` → `v3`)

Never jump straight to a complex multi-agent system. Ship one verified layer at a time, comparing every version on the exact same eval suite.

## Stage `v0` — Deterministic Baseline + Pre-Registered Targets
- Build the simplest rule/keyword baseline (`er-v0` or `baseline_keyword_router`).
- Write `config/targets.json` and commit it *before* running any LLM.
- Record baseline metrics so every future version proves statistical superiority (paired McNemar $p < 0.01$).

## Stage `v1` — Core Engine Upgrade
- **For High-Throughput ER:** Add multi-pass $O(N)$ blocking + 3-engine vectorized scoring (Rules + Fuzzy + Fellegi–Sunter).
- **For Agentic Triage:** Add declarative `config/policy.yaml`, bounded tool-calling investigation, and append-only SHA-256 hash-chained audit logging.

## Stage `v2` — Hardening, Safety Layers & Offline Compilation
- **For High-Throughput ER:** Add constrained anti-chain-merge clustering + Offline LLM Config Compiler (`er_config.yaml` + hard-negative suite).
- **For Agentic Triage:** Add PII redaction, prompt-injection steering flag, deterministic second-reading policy engine, largest-amount check, and add-back layer. Verify **84/84** holds kept in `make ablation`.

## Stage `v3` — Single Point of Access (MCP + API) & Continuous Reliability
- Expose deterministic services and auditable agents over **MCP (JSON-RPC 2.0)** so other applications and coding agents consume them through one governed interface.
- Wire `make test`, `make eval-check`, `make replay-check`, `make ablation`, `make pass-k`, and `make eval-trail` into your **Production Agent Harness** (Antigravity, Claude Code, or Codex).
