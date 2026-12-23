.PHONY: test validate-harnesses compile-harness start demo-triage serve-web

PYTHON ?= .venv/bin/python

test:
	$(PYTHON) -m pytest -v

compile-harness:
	$(PYTHON) -m b2a.harness_compiler --repo .

validate-harnesses:
	$(PYTHON) -m b2a.harness_validator --repo .

start:
	$(PYTHON) -m b2a.wizard

demo-triage:
	$(PYTHON) -m b2a.harness_validator --demo-architecture-score

serve-web:
	$(PYTHON) -m uvicorn b2a.web_app:app --host 127.0.0.1 --port 8002
