# Rule: Eval-First & Auditable Software Engineering (Google Antigravity)

Place this file at `.agent/rules/eval-first-engineering.md` in any workspace.

## Non-Negotiable Engineering Invariants

1. **Define Success Before Building:** Never modify a prompt, policy, or model without a pre-registered `config/targets.json` and decision rule (`DONT_LAUNCH` / `PILOT` / `LAUNCH`). Never move a target after inspecting hold-out results.
2. **Never Read the Sealed Hold-Out During Development:** Treat `holdout` datasets as strictly read-only acceptance gates. Iterate only on `working` and `pinned` suites.
3. **One Change at a Time:** Every experimental iteration (`v1` -> `v2` -> `v3`) must isolate a single change, log the delta in `EXPERIMENTS.md`, and run `make eval-check`.
4. **Separate Code Changes from Model Variance:** Always run `make replay-check` (zero model calls) when editing policy or post-processing code.
5. **Defense-in-Depth for Mandatory Controls:** Never rely on a probabilistic model alone for safety, fraud, or compliance holds. Enforce deterministic second-reading + add-back rules in code and verify with `make ablation` and `make pass-k`.
6. **Zero PII in Prompts or Logs:** Redact sensitive identifiers before any model call and assert `pii_leaks == 0` via `make eval-trail`.
7. **No Unverified Claims:** Never report tests or evals as passing without running the exact `make` target and observing exit code 0.
