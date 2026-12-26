.PHONY: build-latin build-greek build-hebrew build-all tts-vendor docs-build docs-serve audio-generate lint test check

build-latin:
	uv run python -m biblical_fonts.build.latin

build-greek:
	uv run python -m biblical_fonts.build.greek

build-hebrew:
	uv run python -m biblical_fonts.build.hebrew

build-all: build-latin build-greek build-hebrew

tts-vendor:
	uv run python scripts/vendor_neural_tts.py

docs-build: build-all tts-vendor
	uv run zensical build --strict

docs-serve: build-all tts-vendor
	uv run zensical serve --dev-addr localhost:8003

audio-generate:
	uv run python scripts/generate_audio.py

lint:
	uv run ruff check .

test: build-all tts-vendor
	uv run pytest

check: build-all tts-vendor lint test docs-build
