PYTHON ?= /usr/bin/python

.PHONY: test test-api test-container-smoke compose-up compose-down smoke validate

test:
	$(PYTHON) -m pytest -q

test-api:
	$(PYTHON) -m pytest -q tests/test_api.py

test-container-smoke:
	$(PYTHON) -m pytest -q -m container_smoke tests/test_container_smoke.py

compose-up:
	docker compose up --build -d

compose-down:
	docker compose down -v

smoke:
	curl -sS -i http://127.0.0.1:8000/health
	@echo
	curl -sS -i -X POST http://127.0.0.1:8000/v1/predict \
		-H "Content-Type: application/json" \
		-H "X-API-Key: dev-key-123" \
		-d '{"smiles":"CCO","target_property":"bandgap"}'

validate: test test-container-smoke
