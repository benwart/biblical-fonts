.PHONY: build-latin docs-build docs-serve lint test check

build-latin:
	uv run python -m biblical_fonts.build.latin

docs-build: build-latin
	uv run zensical build --strict

docs-serve: build-latin
	uv run zensical serve --dev-addr localhost:8003

lint:
	uv run ruff check .

test: build-latin
	uv run pytest

check: build-latin lint test docs-build
