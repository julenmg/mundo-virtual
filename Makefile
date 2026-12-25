RUN := uv run --locked

.PHONY: check test lint

check: lint ## Style, types and unit tests; the Stop hook runs this
	$(RUN) pytest -q -m "not integration"

test: lint ## Everything, integration tests included; CI runs this
	$(RUN) pytest -q

lint:
	$(RUN) ruff check .
	$(RUN) ruff format --check .
	$(RUN) pyright
