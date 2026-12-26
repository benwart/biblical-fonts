.PHONY: build-latin build-greek build-hebrew build-all docs-build docs-serve audio-generate lint test check

build-latin:
	uv run python -m biblical_fonts.build.latin

build-greek:
	uv run python -m biblical_fonts.build.greek

build-hebrew:
	uv run python -m biblical_fonts.build.hebrew

build-all: build-latin build-greek build-hebrew

docs-build: build-all
	uv run zensical build --strict

docs-serve: build-all
	uv run zensical serve --dev-addr localhost:8003

audio-generate:
	uv run python scripts/generate_audio.py

lint:
	uv run ruff check .

test: build-all
	uv run pytest

check: build-all lint test docs-build
