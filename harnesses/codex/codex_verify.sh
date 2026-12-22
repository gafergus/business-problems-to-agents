#!/usr/bin/env bash
set -euo pipefail

echo "=== Codex Deterministic Verification Gate ==="
make test
make eval-check
make replay-check
make ablation
make pass-k
make eval-trail
echo "=== ALL GATES PASSED ==="
