# 4. The Directory Maker & The Evals Maker

A Production Agent Harness should not be copied by hand from scratch on every new engagement. This repository provides two composable CLI & Python generators—and matching agent skills—that stamp out a governed project and a pre-registered 4-suite evaluation harness in seconds.

---

## 1. The Directory Maker (`src/b2a/directory_maker.py`)

**Purpose:** Bootstrap a clean, audit-ready repository layout with the right architectural skeleton (`deterministic`, `offline-compiled`, or `bounded-agentic`) and all Production Agent Harness files pre-wired.

### What It Generates
```text
<project-name>/
├── GEMINI.md                                  # Gemini CLI / Antigravity rules
├── CLAUDE.md                                  # Claude Code rules
├── AGENTS.md                                  # OpenAI Codex rules
├── codex_verify.sh                            # Codex exit-0 verification gate
├── .claude/
│   ├── settings.json                          # Sealed hold-out deny + Stop eval hook
│   └── commands/run-eval-gate.md              # /run-eval-gate slash command
├── .agent/
│   ├── rules/eval-first-engineering.md        # Always-on eval-first rule
│   └── hooks/
│       ├── pre_commit_eval_gate.sh            # Pre-commit test + eval-check gate
│       └── pii_log_scanner_hook.py            # Unredacted PII/bank-account blocker
├── src/<pkg>/pipeline.py                      # v0 baseline router + pipeline stub
├── tests/test_<pkg>.py                        # Smoke test suite
├── config/                                    # Declarative YAML policies & targets
├── evals/suites/                              # 4 evaluation suites
├── docs/ · notebooks/ · scripts/ · assets/
├── Makefile                                   # make test / eval / replay-check / ablation / pass-k
└── pyproject.toml & .gitignore
```

### Usage
```bash
python -m b2a.directory_maker \
  --name claims-adjudication \
  --pattern bounded-agentic \
  --out /tmp/claims-adjudication
```

---

## 2. The Evals Maker (`src/b2a/evals_maker.py`)

**Purpose:** Enforce **"Step 0: Define Success Before Building"** by generating a pre-registered, cryptographically sealed 4-suite experimental evaluation harness *before* writing model prompts.

### What It Generates
1. **`config/targets.json`** — Pre-registered launch gates (`min_accuracy_holdout`, `max_mandatory_controls_missed = 0`, `min_baseline_advantage_pts`, `max_mcnemar_p_value = 0.01`, `max_pii_leaks_in_logs = 0`, `min_replay_exact_match = 1.0`, `min_pass_pow_k_controls_kept = 1.0`) and the three-outcome decision rule (`DONT_LAUNCH` / `PILOT` / `LAUNCH`).
2. **Four Purpose-Built JSONL Suites (`evals/suites/`):**
   - `working.jsonl` — Capability & run-to-run regression during iterative builds.
   - `pinned.jsonl` — Strict permanent regression cases for failures ruled to be the system's fault.
   - `attacks.jsonl` — Prompt-injection & adversarial safety-layer ablation suite (plus clean control).
   - `holdout_sealed.jsonl` + **`holdout_seal.sha256`** — Sealed acceptance suite with SHA-256 tamper verification.
3. **`evals/EXPERIMENTS.md`** — Structured one-change-at-a-time progressive experiment log (`v0` → `v1` → `v2` → `v3`).
4. **`evals/runner.py`** — Executable harness supporting `eval`, `eval-check`, `replay-check`, `ablation`, `pass-k`, and `eval-trail` plus automatic hold-out SHA-256 seal verification.

### Usage
```bash
python -m b2a.evals_maker \
  --domain claims-adjudication \
  --out /tmp/claims-adjudication \
  --min-accuracy 0.95
```

---

## 3. Combining Both in One Workflow

```bash
# 1. Stamp out the governed project & Production Agent Harnesses
python -m b2a.directory_maker --name claims-adjudication --pattern bounded-agentic --out ./claims-adjudication

# 2. Stamp out the pre-registered 4-suite eval harness & SHA-256 hold-out seal
python -m b2a.evals_maker --domain claims-adjudication --out ./claims-adjudication

# 3. Verify immediately
cd ./claims-adjudication && python evals/runner.py --mode eval-check
```
