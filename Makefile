.PHONY: test validate-harnesses demo-triage

PYTHON ?= .venv/bin/python

test:
	$(PYTHON) -m pytest -v

validate-harnesses:
	$(PYTHON) -m b2a.harness_validator --repo .

demo-triage:
	$(PYTHON) -m b2a.harness_validator --demo-architecture-score
