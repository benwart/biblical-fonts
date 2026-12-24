.PHONY: docs-build docs-serve lint test check

docs-build:
	uv run zensical build --strict

docs-serve:
	uv run zensical serve --dev-addr localhost:8003

lint:
	uv run ruff check .

test:
	uv run pytest

check: lint test docs-build
