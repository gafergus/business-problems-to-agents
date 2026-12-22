# Multi-Agent Subagent Role Contracts

When decomposing a complex business workflow into specialist subagents, define explicit **ownership, allowed tools, and typed handoff schemas** for each role:

1. **Intake & Redaction Agent:** Sanitizes PII/secrets and flags prompt-injection steering *before* any LLM sees user text.
2. **Domain / Entity Resolution Agent:** Queries master registries or deterministic ER MCP servers (`enterprise-healthcare-er`).
3. **Risk & Compliance Specialist Agent:** Checks sanctions, fraud anomalies, duplicate ledgers, and policy limits.
4. **Policy Arbiter Agent:** Synthesizes specialist findings and runs deterministic second-reading + add-back enforcement.
5. **Audit & Memory Agent:** Commits hash-chained traces to immutable storage and indexes redacted takeaways into long-term episodic memory.
