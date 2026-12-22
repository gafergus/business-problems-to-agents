# GEMINI.md — Production Agent Harness for Gemini CLI & Google Antigravity

Drop this file into the root of any repository alongside `.agent/rules/`, `.agent/skills/`, and `harnesses/shared/`.

## Core Directives
1. **Architecture Before Code:** Classify every problem into Pure Deterministic, Offline-LLM-Compiled Deterministic Hot Path (100M+ scale), or Bounded Online Agent with Defense-in-Depth.
2. **Pre-Registered Evals Only:** Read `config/targets.json` before changing any prompt, policy, or model. Never edit targets after inspecting hold-out results.
3. **Sub-File References (Read When Relevant):**
   - Long-Term Storage & Memory Architecture: `harnesses/shared/LONG_TERM_STORAGE.md`
   - Generally Useful MCP Servers: `harnesses/shared/USEFUL_MCP_SERVERS.md`
   - Multi-Agent Subagent Role Contracts: `harnesses/shared/SUBAGENT_ROLES.md`
   - Production Change Control Checklist: `harnesses/shared/PRODUCTION_CHANGE_CHECKLIST.md`
4. **Mandatory Verification Before Finishing:**
   ```bash
   make test && make eval-check && make replay-check && make ablation && make pass-k && make eval-trail
   ```
5. **Sealed Hold-Out Rule:** Never inspect or tune prompts on hold-out files.
