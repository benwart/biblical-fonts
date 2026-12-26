from __future__ import annotations

import re
import shutil
import subprocess
import tomllib
from html.parser import HTMLParser
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = REPO_ROOT / "docs"
VENDOR_DIR = DOCS_DIR / "assets" / "vendor" / "neural-tts"
JS_DIR = DOCS_DIR / "javascripts"
ZENSICAL_TOML = REPO_ROOT / "zensical.toml"
GITIGNORE = REPO_ROOT / ".gitignore"
EXTRA_CSS = DOCS_DIR / "stylesheets" / "extra.css"
PHONEMIZER_TEST = REPO_ROOT / "tests" / "test_tts_phonemizer.mjs"

EXPECTED_PAGE_FONTS: dict[str, list[str]] = {
    "index.md": ["latin", "greek", "hebrew"],
    "fonts/latin.md": ["latin"],
    "fonts/greek.md": ["greek"],
    "fonts/hebrew.md": ["hebrew"],
}

REQUIRED_ORT_FILES = (
    "ort/ort.wasm.min.mjs",
    "ort/ort-wasm-simd-threaded.mjs",
    "ort/ort-wasm-simd-threaded.wasm",
)
VOICE_LANGS = ("latin", "greek", "hebrew")
REQUIRED_VOICE_FILES = ("model.onnx", "model.onnx.json", "MODEL_CARD")

FORBIDDEN_JS_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("innerHTML", re.compile(r"\binnerHTML\b")),
    ("outerHTML", re.compile(r"\bouterHTML\b")),
    ("insertAdjacentHTML", re.compile(r"\binsertAdjacentHTML\b")),
    ("document.write", re.compile(r"\bdocument\.write\b")),
    ("eval(", re.compile(r"\beval\s*\(")),
    ("new Function", re.compile(r"\bnew\s+Function\b")),
    ("http://", re.compile(r"http://")),
    ("https://", re.compile(r"https://")),
    ("espeak-ng", re.compile(r"espeak-ng", re.IGNORECASE)),
)


class _SpecimenParser(HTMLParser):
    """Extract each data-lectio-specimen block and its TTS control attributes."""

    VOID_TAGS = frozenset(
        {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source"}
    )

    def __init__(self) -> None:
        super().__init__()
        self.specimens: list[dict[str, object]] = []
        self._stack: list[dict[str, object]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = dict(attrs)
        if "data-lectio-specimen" in attr_map:
            entry: dict[str, object] = {
                "font": attr_map.get("data-lectio-font"),
                "play": 0,
                "rate": 0,
                "rate_controls": [],
                "rate_value": 0,
                "datalists": {},
                "status": 0,
                "depth": 1,
                "_active_datalist": None,
            }
            self.specimens.append(entry)
            self._stack.append(entry)
            return

        if not self._stack:
            return

        current = self._stack[-1]
        if tag not in self.VOID_TAGS:
            current["depth"] = int(current["depth"]) + 1

        if "data-lectio-tts-play" in attr_map:
            current["play"] = int(current["play"]) + 1
        if "data-lectio-tts-rate" in attr_map:
            current["rate"] = int(current["rate"]) + 1
            rate_controls = current["rate_controls"]
            assert isinstance(rate_controls, list)
            rate_controls.append({"tag": tag, "attrs": attr_map})
        if "data-lectio-tts-rate-value" in attr_map:
            current["rate_value"] = int(current["rate_value"]) + 1
        if tag == "datalist" and attr_map.get("id"):
            datalist_id = str(attr_map["id"])
            datalists = current["datalists"]
            assert isinstance(datalists, dict)
            datalists[datalist_id] = []
            current["_active_datalist"] = datalist_id
        elif tag == "option" and current.get("_active_datalist"):
            datalists = current["datalists"]
            assert isinstance(datalists, dict)
            datalists[str(current["_active_datalist"])].append(
                (attr_map.get("value"), attr_map.get("label"))
            )
        if "data-lectio-tts-status" in attr_map:
            current["status"] = int(current["status"]) + 1

    def handle_endtag(self, tag: str) -> None:
        if not self._stack or tag in self.VOID_TAGS:
            return
        current = self._stack[-1]
        if tag == "datalist":
            current["_active_datalist"] = None
        current["depth"] = int(current["depth"]) - 1
        if int(current["depth"]) <= 0:
            self._stack.pop()


def test_all_four_docs_pages_have_complete_tts_controls() -> None:
    total_specimens = 0
    for rel_path, expected_fonts in EXPECTED_PAGE_FONTS.items():
        md_path = DOCS_DIR / rel_path
        assert md_path.is_file(), f"Missing docs page: {md_path}"
        parser = _SpecimenParser()
        parser.feed(md_path.read_text(encoding="utf-8"))

        found_fonts = [entry["font"] for entry in parser.specimens]
        assert found_fonts == expected_fonts, (
            f"{rel_path}: expected data-lectio-font={expected_fonts}, got {found_fonts}"
        )
        for entry in parser.specimens:
            assert entry["play"] == 1, f"{rel_path} ({entry['font']}): expected 1 play button"
            assert entry["rate"] == 1, f"{rel_path} ({entry['font']}): expected 1 speed slider"
            assert entry["rate_value"] == 1, (
                f"{rel_path} ({entry['font']}): expected 1 speed readout"
            )
            assert entry["status"] == 1, f"{rel_path} ({entry['font']}): expected 1 status region"

            rate_controls = entry["rate_controls"]
            assert isinstance(rate_controls, list) and len(rate_controls) == 1
            rate_ctrl = rate_controls[0]
            assert rate_ctrl["tag"] == "input", (
                f"{rel_path} ({entry['font']}): speed control must be <input>"
            )
            rate_attrs = rate_ctrl["attrs"]
            assert rate_attrs.get("type") == "range"
            assert rate_attrs.get("min") == "0"
            assert rate_attrs.get("max") == "3"
            assert rate_attrs.get("step") == "1"
            assert rate_attrs.get("value") == "2"
            assert rate_attrs.get("aria-label")
            assert rate_attrs.get("aria-valuetext") == "1x"

            list_id = rate_attrs.get("list")
            datalists = entry["datalists"]
            assert isinstance(datalists, dict)
            assert list_id and list_id in datalists, (
                f"{rel_path} ({entry['font']}): speed slider missing matching <datalist>"
            )
            assert datalists[list_id] == [
                ("0", "0.5x"),
                ("1", "0.75x"),
                ("2", "1x"),
                ("3", "1.5x"),
            ]

        total_specimens += len(parser.specimens)

    assert total_specimens == 6, f"Expected 6 specimens across 4 pages, found {total_specimens}"


def test_zensical_toml_loads_tts_phonemizer_before_tts() -> None:
    config = tomllib.loads(ZENSICAL_TOML.read_text(encoding="utf-8"))
    extra_js = config["project"]["extra_javascript"]
    assert "javascripts/tts-preprocess.js" not in extra_js
    assert "javascripts/tts-phonemizer.js" in extra_js
    assert "javascripts/tts.js" in extra_js
    assert extra_js.index("javascripts/tts-phonemizer.js") < extra_js.index("javascripts/tts.js")


def test_gitignore_excludes_vendored_neural_tts() -> None:
    lines = [
        line.strip()
        for line in GITIGNORE.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]
    assert "docs/assets/vendor/neural-tts/" in lines
    assert "docs/assets/vendor/espeak-ng/" not in lines


def test_vendored_neural_tts_assets_present_and_valid() -> None:
    for rel_path in REQUIRED_ORT_FILES:
        path = VENDOR_DIR / rel_path
        assert path.is_file(), (
            f"Missing vendored ORT asset {path}; run `uv run python scripts/vendor_neural_tts.py`"
        )
        assert path.stat().st_size > 0, f"Vendored ORT asset {path} is empty"

    wasm_path = VENDOR_DIR / "ort" / "ort-wasm-simd-threaded.wasm"
    wasm_header = wasm_path.read_bytes()[:4]
    assert wasm_header == b"\x00asm", f"Invalid WASM header in {wasm_path.name}: {wasm_header!r}"

    for lang in VOICE_LANGS:
        for filename in REQUIRED_VOICE_FILES:
            path = VENDOR_DIR / "voices" / lang / filename
            assert path.is_file(), (
                f"Missing vendored voice asset {path}; "
                "run `uv run python scripts/vendor_neural_tts.py`"
            )
            assert path.stat().st_size > 0, f"Vendored voice asset {path} is empty"


def test_tts_js_security_hygiene() -> None:
    tts_files = sorted(JS_DIR.glob("tts*.js"))
    specimen_js = JS_DIR / "specimen.js"
    if specimen_js.is_file():
        tts_files.append(specimen_js)
    assert tts_files, "No docs/javascripts/tts*.js files found"

    for js_path in tts_files:
        source = js_path.read_text(encoding="utf-8")
        for label, pattern in FORBIDDEN_JS_PATTERNS:
            assert pattern.search(source) is None, (
                f"Forbidden pattern {label!r} found in {js_path.relative_to(REPO_ROOT)}"
            )


def test_tts_marker_css_and_modal_actions_alignment() -> None:
    css = EXTRA_CSS.read_text(encoding="utf-8")
    for selector in (
        ".lectio-tts-preview",
        ".lectio-tts-word",
        ".lectio-tts-word--active",
        ".lectio-tts-modal__actions",
        "prefers-reduced-motion",
    ):
        assert selector in css, f"Missing expected CSS rule {selector!r} in {EXTRA_CSS}"

    tts_js = (JS_DIR / "tts.js").read_text(encoding="utf-8")
    assert "lectio-tts-modal__actions" in tts_js
    assert "lectio-tts-modal__footer" not in tts_js
    assert "lectio-tts-word--active" in tts_js
    assert 'aria-current", "true"' in tts_js
    assert "Loading..." not in tts_js
    assert "Loading\\u2026" not in tts_js
    assert "Loading\u2026" not in tts_js
    for scale in ("2.0", "1.333", "1.0", "0.667"):
        assert scale in tts_js, f"Missing speed stop lengthScale {scale} in tts.js"


def test_node_tts_phonemizer_unit_suite() -> None:
    node_bin = shutil.which("node")
    assert node_bin is not None, "node executable is required to run tests/test_tts_phonemizer.mjs"
    assert PHONEMIZER_TEST.is_file(), f"Missing JS test file: {PHONEMIZER_TEST}"

    result = subprocess.run(
        [node_bin, "--test", str(PHONEMIZER_TEST)],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, (
        f"node --test {PHONEMIZER_TEST.name} failed (exit {result.returncode}):\n"
        f"stdout:\n{result.stdout}\nstderr:\n{result.stderr}"
    )
