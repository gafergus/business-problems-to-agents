.PHONY: test validate-harnesses compile-harness sync-mcp-registry start start-interactive demo-triage serve-web

PYTHON ?= .venv/bin/python

test:
	$(PYTHON) -m pytest -v

compile-harness:
	$(PYTHON) -m b2a.harness_compiler --repo .

validate-harnesses:
	$(PYTHON) -m b2a.harness_validator --repo .

sync-mcp-registry:
	$(PYTHON) -m b2a.mcp_registry

start:
	$(PYTHON) -m b2a.wizard

start-interactive:
	$(PYTHON) -m b2a.wizard --interactive

demo-triage:
	$(PYTHON) -m b2a.harness_validator --demo-architecture-score

serve-web:
	$(PYTHON) -m uvicorn b2a.web_app:app --host 127.0.0.1 --port 8002
