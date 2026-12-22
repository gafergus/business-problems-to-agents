# CLAUDE.md — Production Agent Harness for Claude Code

## Project Mission & Architecture Guardrails
- **Hot-path vs. Agentic boundary:** Never place LLM calls inside high-throughput (>1M/day) or low-latency (<50ms) pipelines. Compile declarative YAML configs offline; run pure deterministic/probabilistic code in production.
- **Defense-in-Depth:** Every mandatory compliance/fraud/clinical hold must be enforced in deterministic code (second reading + add-back). The model may add a hold, never remove one.
- **Immutable Auditability:** Every agent run must log `shown` (PII-redacted input), `raw` (raw model output), tool trace, rules fired, and SHA-256 hash chain.

## Mandatory Verification Commands (Run Before Any Commit or PR)
```bash
make test           # Unit & contract tests
make eval-check     # Pre-registered targets + pinned regression gate
make replay-check   # Zero-model-call replay of saved raw model outputs
make ablation       # 84-case fooled-model safety-layer ablation
make pass-k         # Repeat-trial pass^k reliability check
make eval-trail     # SHA-256 hash-chain & zero-PII log verification
```

## Sealed Hold-Out Policy
- NEVER open, inspect, or tune prompts against hold-out files during development.
- Log every working-set change one variable at a time before proposing a release candidate.
