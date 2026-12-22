# Production Agent Harness Comparison: Antigravity vs. Claude Code vs. Codex

The best AI engineering teams do not rely on model memory for discipline—they encode their **eval gates, sealed hold-outs, replay checks, and safety invariants** directly into the coding agent's harness.

| Guardrail / Capability | Google Antigravity | Claude Code | OpenAI Codex |
| :--- | :--- | :--- | :--- |
| **Always-On Engineering Rules** | `.agent/rules/eval-first-engineering.md` | `CLAUDE.md` | `AGENTS.md` |
| **Reusable Eval Workflow** | `.agent/skills/progressive-eval-workflow/SKILL.md` | `.claude/commands/run-eval-gate.md` | `codex_verify.sh` + `Makefile` |
| **Hold-Out Seal Protection** | Rule + Pre-command review / sandbox deny | `.claude/settings.json` `permissions.deny` + `PreToolUse` hook | Read-only sandbox mount + separate hold-out CI stage |
| **Automatic Stop / Pre-Commit Gate** | Skill verification step (`make eval-check`) | `Stop` hook running `make test && make eval-check` | `./codex_verify.sh` mandatory exit-0 gate |
| **External System MCP Wiring** | `mcp_config.json` (ER + Procurement MCPs) | `.mcp.json` / `claude mcp add` | MCP config in Codex CLI settings |
| **Determinism & Replay** | `make replay-check` + `make eval-trail` | `make replay-check` + `make eval-trail` | `make replay-check` + `make eval-trail` |
