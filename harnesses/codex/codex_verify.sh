#!/usr/bin/env bash
# COMPILED FROM config/harness.yaml (hash=46a27817894128a5)
set -euo pipefail
echo '=== Codex Deterministic Verification Gate ==='
make test
make eval-check
make replay-check
make ablation
make pass-k
make eval-trail
echo '=== ALL GATES PASSED ==='
