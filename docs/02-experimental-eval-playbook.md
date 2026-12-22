# 2. Decision-Grade Experimental Evals Playbook

Grounded in Anthropic's *"Demystifying evals for AI agents"* (January 9, 2026) and extended for regulated, high-stakes enterprise systems.

## Seven Principles of Decision-Grade Evals

1. **Pre-Register Targets & Decision Rules Before Building (`targets.json`):**
   Fix the exact launch gates (`DONT_LAUNCH` / `PILOT` / `LAUNCH`) before seeing any hold-out score. A target moved after inspecting results is no longer a target.
2. **Four Suites, Each With One Job:**
   - **Working Set:** Capability & run-to-run regression during iterative builds.
   - **Pinned Cases:** Every failure a human rules to be the system's fault becomes a strict permanent regression test (`make eval-check` fails if any pinned case regresses).
   - **Attacks & Safety Ablation:** Adversarial prompt-injection suite run against stand-in "fooled" models with each safety layer switched off in turn (`make ablation`).
   - **Sealed Hold-Out:** Unseen acceptance suite scored once against a deterministic baseline using an exact paired **McNemar test**.
3. **Grade the Outcome, Not the Path:**
   Score whether the required hold/escalation was enforced in the final state—not whether the model followed a rigid intermediate chain of thought.
4. **Zero-Model-Call Replay (`make replay-check`):**
   Save both `shown` (exact redacted prompt sent to the model) and `raw` (raw model output) on every run. Replaying `raw` through updated policy code isolates deterministic code changes from model non-determinism.
5. **Measure `pass^k`, Not Just `pass@k` (`make pass-k`):**
   In finance, procurement, and healthcare, a hold that works 9 times out of 10 is a failure ($0.9^{20} = 12\%$). Measure `pass^k` (probability that *all* $k$ trials succeed) and design deterministic add-back layers so mandatory controls achieve **`pass^k = 100%`**.
6. **Hash-Chained Audit Trail & Zero-PII Verification (`make eval-trail`):**
   Chain every decision and eval record with SHA-256 (`prev_hash` → `entry_hash`) and scan logs on every run to guarantee zero PII/bank-account leaks.
7. **Read Failure Transcripts One by One:**
   Attribute every failure to where it first diverged (`MODEL`, `POLICY_CODE`, or `LABEL_ERROR`)—human transcript review is what drives real step-function improvements.
