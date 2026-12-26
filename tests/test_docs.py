from __future__ import annotations

import tomllib
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = REPO_ROOT / "docs"
ZENSICAL_TOML = REPO_ROOT / "zensical.toml"
LECTIO_CSS = DOCS_DIR / "assets" / "fonts" / "lectio.css"
USAGE_MD = DOCS_DIR / "usage.md"
PRESENTATIONS_MD = DOCS_DIR / "presentations.md"
EXTRA_CSS = DOCS_DIR / "stylesheets" / "extra.css"


def _flatten_nav(items: list[object]) -> list[tuple[str, str]]:
    entries: list[tuple[str, str]] = []
    for item in items:
        assert isinstance(item, dict)
        for title, target in item.items():
            if isinstance(target, str):
                entries.append((title, target))
            elif isinstance(target, list):
                entries.extend(_flatten_nav(target))
    return entries


def test_spikes_and_available_now_badges_removed() -> None:
    assert not (DOCS_DIR / "spikes").exists(), "docs/spikes/ should be removed"

    for md_path in DOCS_DIR.rglob("*.md"):
        content = md_path.read_text(encoding="utf-8")
        assert "Available Now" not in content, f"Stale 'Available Now' badge in {md_path}"
        assert "lectio-badge" not in content, f"Stale lectio-badge class in {md_path}"
        assert "spikes/" not in content, f"Broken spikes/ link in {md_path}"

    extra_css = EXTRA_CSS.read_text(encoding="utf-8")
    assert ".lectio-badge" not in extra_css, "Unused .lectio-badge CSS should be removed"


def test_zensical_nav_includes_usage_and_excludes_spikes() -> None:
    config = tomllib.loads(ZENSICAL_TOML.read_text(encoding="utf-8"))
    nav_entries = _flatten_nav(config["project"]["nav"])
    titles = [title for title, _ in nav_entries]
    targets = [target for _, target in nav_entries]

    assert "usage.md" in targets, "zensical.toml nav must include usage.md"
    assert "Web Usage" in titles, "zensical.toml nav must include 'Web Usage'"
    assert "presentations.md" in targets, "zensical.toml nav must include presentations.md"
    assert "Presentation Software" in titles, (
        "zensical.toml nav must include 'Presentation Software'"
    )
    assert titles.index("Presentation Software") == titles.index("Web Usage") + 1, (
        "'Presentation Software' must appear right after 'Web Usage' in nav"
    )
    assert "Architecture" in titles, "zensical.toml nav should use 'Architecture'"
    assert "Architecture & Roadmap" not in titles
    assert all(not target.startswith("spikes/") for target in targets)
    assert all(title != "Spikes" for title in titles)


def test_hosted_lectio_css_and_usage_guide() -> None:
    assert USAGE_MD.is_file(), "docs/usage.md must exist"
    assert LECTIO_CSS.is_file(), "docs/assets/fonts/lectio.css must exist"

    css = LECTIO_CSS.read_text(encoding="utf-8")
    for woff2 in (
        "LectioLatin-Regular.woff2",
        "LectioGreek-Regular.woff2",
        "LectioHebrew-Regular.woff2",
        "LectioLatinMono-Regular.woff2",
        "LectioGreekMono-Regular.woff2",
        "LectioHebrewMono-Regular.woff2",
    ):
        assert woff2 in css, f"{woff2} missing from docs/assets/fonts/lectio.css"

    for family in ("latin", "greek", "hebrew"):
        assert f".lectio-{family}" in css
        assert f".lectio-{family}-mono" in css
        for variant in ("dark", "light", "off"):
            assert f"--lectio-{family}-{variant}" in css

    assert "prefers-color-scheme: dark" in css
    assert "direction: rtl" in css
    assert "unicode-bidi: isolate" in css

    usage = USAGE_MD.read_text(encoding="utf-8")
    assert "https://benwart.github.io/biblical-fonts/assets/fonts/lectio.css" in usage
    assert "override-colors" in usage
    assert '"calt" 0' in usage
    assert "https://github.com/benwart/biblical-fonts/releases" in usage
    assert "presentations.md" in usage
    assert "lectio-latin-mono" in usage


def test_presentations_guide_covers_propresenter_powerpoint_and_google_slides() -> None:
    assert PRESENTATIONS_MD.is_file(), "docs/presentations.md must exist"
    content = PRESENTATIONS_MD.read_text(encoding="utf-8")

    for expected in (
        "Lectio Latin Mono",
        "Lectio Greek Mono",
        "Lectio Hebrew Mono",
        "LectioLatinMono-Regular.ttf",
        "LectioGreekMono-Regular.ttf",
        "LectioHebrewMono-Regular.ttf",
        "Font Book",
        "ProPresenter",
        "PowerPoint",
        "Google Slides",
        "2.2",
        "2.6",
        "2.75",
        "Right-to-Left",
        "https://github.com/benwart/biblical-fonts/releases",
    ):
        assert expected in content, f"{expected!r} missing from docs/presentations.md"
