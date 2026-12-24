.PHONY: docs-build docs-serve check

docs-build:
	uv run zensical build --strict

docs-serve:
	uv run zensical serve --dev-addr localhost:8003

check: docs-build
