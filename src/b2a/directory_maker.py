"""Directory Maker: Scaffold a complete, production-grade AI project & Agent Harness in one command.

Usage:
    python -m b2a.directory_maker --name my-claims-triage --pattern bounded-agentic --out ./my-claims-triage
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Literal

PatternType = Literal["deterministic", "offline-compiled", "bounded-agentic"]

_REPO_ROOT = Path(__file__).resolve().parents[2]


def create_project_directory(
    project_name: str,
    out_dir: Path,
    pattern: PatternType = "bounded-agentic",
    include_harnesses: bool = True,
) -> dict[str, object]:
    """Create a complete project directory with code, config, tests, notebooks, and Agent Harnesses."""
    pkg = project_name.lower().replace("-", "_").replace(" ", "_")
    out_dir.mkdir(parents=True, exist_ok=True)

    dirs = [
        f"src/{pkg}",
        "config",
        "docs",
        "evals/suites",
        "notebooks",
        "tests",
        "scripts",
        "assets",
    ]
    for d in dirs:
        (out_dir / d).mkdir(parents=True, exist_ok=True)

    created_files: list[str] = []

    def _write(rel: str, content: str) -> None:
        p = out_dir / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
        created_files.append(rel)

    _write(
        ".gitignore",
        "__pycache__/\n*.py[cod]\n.venv/\nruns/\ndata_cache/\n*.sqlite\n*.db\n.ipynb_checkpoints/\n.pytest_cache/\n.DS_Store\n",
    )
    _write(
        "pyproject.toml",
        f"""[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "{project_name}"
version = "0.1.0"
requires-python = ">=3.10"
dependencies = ["pydantic>=2.6.0", "pyyaml>=6.0.1"]

[project.optional-dependencies]
dev = ["pytest>=8.0.0"]

[tool.hatch.build.targets.wheel]
packages = ["src/{pkg}"]

[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["src"]
""",
    )
    _write(
        "Makefile",
        """PYTHON ?= .venv/bin/python

.PHONY: test eval eval-check replay-check ablation pass-k eval-trail

test:
\t$(PYTHON) -m pytest -v

eval:
\t$(PYTHON) evals/runner.py --mode eval

eval-check:
\t$(PYTHON) evals/runner.py --mode eval-check

replay-check:
\t$(PYTHON) evals/runner.py --mode replay-check

ablation:
\t$(PYTHON) evals/runner.py --mode ablation

pass-k:
\t$(PYTHON) evals/runner.py --mode pass-k --k 5

eval-trail:
\t$(PYTHON) evals/runner.py --mode eval-trail
""",
    )
    _write(f"src/{pkg}/__init__.py", f'"""{project_name} ({pattern} architecture)."""\n')
    _write(
        f"src/{pkg}/pipeline.py",
        f'''"""Core {pattern} pipeline for {project_name}."""

from __future__ import annotations

from typing import Any


def baseline_router(event: dict[str, Any]) -> dict[str, Any]:
    """Deterministic v0 baseline router for paired McNemar eval comparison."""
    return {{"action": "REVIEW", "rules_fired": ["BASELINE_DEFAULT"]}}


def run_pipeline(event: dict[str, Any]) -> dict[str, Any]:
    """Replace with progressive v1 -> v2 -> v3 implementation."""
    return {{"action": "APPROVE", "requires_hold": False, "rules_fired": []}}
''',
    )
    _write(
        f"tests/test_{pkg}.py",
        f'''from {pkg}.pipeline import baseline_router, run_pipeline


def test_smoke() -> None:
    assert "action" in baseline_router({{"text": "sample"}})
    assert "action" in run_pipeline({{"text": "sample"}})
''',
    )
    _write(
        "README.md",
        f"""# {project_name}

Architecture pattern: **`{pattern}`** (scaffolded by `b2a.directory_maker`).

## Quickstart
```bash
uv venv && source .venv/bin/activate
uv pip install -e ".[dev]"
make test
make eval-check
```
""",
    )

    # Copy Production Agent Harness files (GEMINI.md, CLAUDE.md, AGENTS.md, Rules, Skills, Hooks)
    if include_harnesses:
        harness_copies = [
            (".github/workflows/eval-gate.yml", ".github/workflows/eval-gate.yml"),
            ("config/harness.yaml", "config/harness.yaml"),
            ("harnesses/gemini/GEMINI.md", "GEMINI.md"),
            ("harnesses/claude-code/CLAUDE.md", "CLAUDE.md"),
            ("harnesses/claude-code/.claude/settings.json", ".claude/settings.json"),
            ("harnesses/claude-code/.claude/commands/run-eval-gate.md", ".claude/commands/run-eval-gate.md"),
            ("harnesses/claude-code/.claude/commands/start-business-problem.md", ".claude/commands/start-business-problem.md"),
            ("harnesses/claude-code/.claude/agents/researcher.md", ".claude/agents/researcher.md"),
            ("harnesses/claude-code/.claude/agents/implementer.md", ".claude/agents/implementer.md"),
            ("harnesses/claude-code/.claude/agents/adversarial-reviewer.md", ".claude/agents/adversarial-reviewer.md"),
            ("harnesses/claude-code/.claude/agents/eval-runner.md", ".claude/agents/eval-runner.md"),
            ("harnesses/codex/AGENTS.md", "AGENTS.md"),
            ("harnesses/codex/codex_verify.sh", "codex_verify.sh"),
            ("harnesses/codex/start_problem.sh", "start_problem.sh"),
            ("harnesses/antigravity/.agent/rules/eval-first-engineering.md", ".agent/rules/eval-first-engineering.md"),
            ("harnesses/antigravity/.agent/hooks/pre_commit_eval_gate.sh", ".agent/hooks/pre_commit_eval_gate.sh"),
            ("harnesses/antigravity/.agent/hooks/pii_log_scanner_hook.py", ".agent/hooks/pii_log_scanner_hook.py"),
            ("harnesses/antigravity/.agent/hooks/destructive_and_holdout_guard.py", ".agent/hooks/destructive_and_holdout_guard.py"),
            ("harnesses/antigravity/.agent/hooks/session_context_injector.py", ".agent/hooks/session_context_injector.py"),
            ("harnesses/templates/scoped_rules/src_RULES.md", "src/RULES.md"),
            ("harnesses/templates/scoped_rules/evals_RULES.md", "evals/RULES.md"),
            ("harnesses/templates/scoped_rules/config_RULES.md", "config/RULES.md"),
        ]
        for src_rel, dst_rel in harness_copies:
            src_p = _REPO_ROOT / src_rel
            if src_p.exists():
                _write(dst_rel, src_p.read_text(encoding="utf-8"))

    return {
        "project_name": project_name,
        "package": pkg,
        "pattern": pattern,
        "output_dir": str(out_dir),
        "files_created": len(created_files),
        "files": sorted(created_files),
    }


def main() -> None:
    p = argparse.ArgumentParser(description="Directory Maker: Scaffold a production AI repo & Agent Harness.")
    p.add_argument("--name", required=True, help="Project name (e.g. claims-triage)")
    p.add_argument("--pattern", choices=["deterministic", "offline-compiled", "bounded-agentic"], default="bounded-agentic")
    p.add_argument("--out", type=Path, required=True, help="Output directory path")
    p.add_argument("--no-harnesses", action="store_true")
    args = p.parse_args()

    report = create_project_directory(
        args.name, args.out, pattern=args.pattern, include_harnesses=not args.no_harnesses
    )
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
