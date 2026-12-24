"""CLI entry point to build Lectio Latin (.ttf, .woff2, OFL.txt, docs asset)."""

from __future__ import annotations

import shutil
from dataclasses import dataclass
from pathlib import Path

from fontTools.ttLib import TTFont

from biblical_fonts.build.colr_builder import (
    build_cue_glyphs_and_color_tables,
    ensure_aeacute_glyphs,
)
from biblical_fonts.build.fea_compiler import collect_latin_glyph_specs, compile_latin_fea
from biblical_fonts.build.naming import apply_lectio_latin_naming
from biblical_fonts.build.upstream import ensure_upstream_font
from biblical_fonts.specs.loader import load_rules

FONT_STEM = "LectioLatin-Regular"


@dataclass(frozen=True)
class BuildArtifacts:
    ttf_path: Path
    woff2_path: Path
    ofl_path: Path
    docs_woff2_path: Path


def find_repo_root() -> Path:
    """Locate repository root containing specs/latin/rules.yaml."""
    candidate = Path(__file__).resolve().parents[3]
    if (candidate / "specs" / "latin" / "rules.yaml").exists():
        return candidate
    return Path.cwd()


def build_latin_font(repo_root: Path | None = None) -> BuildArtifacts:
    """Build LectioLatin-Regular.ttf and .woff2 from pinned Source Serif 4 + specs."""
    root = repo_root or find_repo_root()
    rules = load_rules(root / "specs" / "latin" / "rules.yaml")
    upstream_ttf = ensure_upstream_font(root)

    font = TTFont(upstream_ttf)
    ensure_aeacute_glyphs(font)
    specs = collect_latin_glyph_specs(font, rules)
    build_cue_glyphs_and_color_tables(font, specs)
    compile_latin_fea(font, rules)
    apply_lectio_latin_naming(font)

    dist_dir = root / "dist"
    dist_dir.mkdir(parents=True, exist_ok=True)
    ttf_path = dist_dir / f"{FONT_STEM}.ttf"
    woff2_path = dist_dir / f"{FONT_STEM}.woff2"
    ofl_path = dist_dir / "OFL.txt"

    font.flavor = None
    font.save(ttf_path)

    woff2_font = TTFont(ttf_path)
    woff2_font.flavor = "woff2"
    woff2_font.save(woff2_path)
    woff2_font.close()
    font.close()

    shutil.copy2(root / "fonts" / "latin" / "OFL.txt", ofl_path)

    docs_fonts_dir = root / "docs" / "assets" / "fonts"
    docs_fonts_dir.mkdir(parents=True, exist_ok=True)
    docs_woff2_path = docs_fonts_dir / f"{FONT_STEM}.woff2"
    shutil.copy2(woff2_path, docs_woff2_path)

    return BuildArtifacts(
        ttf_path=ttf_path,
        woff2_path=woff2_path,
        ofl_path=ofl_path,
        docs_woff2_path=docs_woff2_path,
    )


def main() -> None:
    artifacts = build_latin_font()
    print(
        f"Built {artifacts.ttf_path} ({artifacts.ttf_path.stat().st_size:,} bytes) "
        f"and {artifacts.woff2_path} ({artifacts.woff2_path.stat().st_size:,} bytes)"
    )


if __name__ == "__main__":
    main()
