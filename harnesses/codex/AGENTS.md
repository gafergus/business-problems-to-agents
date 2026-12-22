# AGENTS.md — Production Agent Harness for OpenAI Codex

## Operating Rules
1. **Eval-First Development:** Always check `config/targets.json` before changing code or prompts. Never edit `config/targets.json` to make a failing run pass.
2. **One Change Per Commit:** Isolate prompt/model changes from deterministic policy-code changes. When changing policy code, run `make replay-check` to prove exact code impact with zero model calls.
3. **Never Bypass Safety Layers:** Do not weaken `enable_pii_redaction`, `enable_second_reading`, `enable_largest_amount_check`, or `enable_add_back` in `config/policy.yaml`.
4. **Verification Gate:** Before concluding any task, execute `./codex_verify.sh` and confirm exit code 0.
5. **Auditability:** All decisions and eval runs must pass `make eval-trail` with `valid: true` and `pii_leak_entries: 0`.
