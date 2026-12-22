# 1. Translating Real Business Problems into Deterministic vs. Agentic Architectures

The #1 mistake teams make with LLMs is treating every business problem as an online agent. Production AI engineering starts by separating **where LLMs build the software (offline)** from **where LLMs make decisions (online)**.

## The Three-Tier Architecture Matrix

| Pattern | When to Use | Throughput / Latency | Worked Case Study |
| :--- | :--- | :--- | :--- |
| **1. Pure Deterministic Code** | Low ambiguity, explicit rules, fixed schemas | Unlimited / <1 ms | Tax calculation, ledger posting |
| **2. Offline LLM Config Compiler + Deterministic Hot Path** | High volume (>1M/day), strict latency (<50 ms), noisy multi-source data where rules/weights are tedious to author by hand | **100M+ records** / <20 ms | **[`enterprise-er-and-agentic-decisions`](https://github.com/gafergus/enterprise-er-and-agentic-decisions)** (Healthcare FEBRL Patient EMPI) |
| **3. Bounded Online Agent + Deterministic Safety Layers** | Lower volume, high dollar/compliance stakes, unstructured text + multi-tool investigation | 100–50k/day / 1–5 s | **[`agentic-blueprint`](https://github.com/gafergus/agentic-blueprint)** (B2B Vendor & Procurement Risk) |

## Why High-Throughput Entity Resolution Must NOT Be Agentic on the Hot Path
At 100M healthcare patient records:
- Calling an LLM even once per candidate pair costs **$100k–$1M+ per batch**, violates sub-second EHR registration SLAs, and introduces non-deterministic patient overlays.
- Instead, use the LLM **offline** (`offline_compiler.py`) to profile sample schemas, propose blocking keys, synthesize adversarial hard negatives, and emit a versioned, Pydantic-validated `er_config.yaml`. Production runs pure $O(N)$ blocking + vectorized 3-engine scoring (Rules + Fuzzy + Fellegi–Sunter) + constrained graph clustering behind a unified **REST API + MCP Server**.

## Why B2B Procurement Risk Triage *Should* Be Agentic (with Guardrails)
At 2,500 complex invoices/vendors per day with $50k+ wire fraud (BEC), duplicate invoicing, parent–subsidiary rollups, and sanctions risk:
- Keyword routers miss 25–30% of real cases and drown analysts in false alarms.
- A bounded tool-calling agent investigates registry, hierarchy, invoice history, bank drift, and sanctions—while **deterministic defense-in-depth safety layers** guarantee that a prompt injection or stochastic trial can never remove a policy-mandated hold.
