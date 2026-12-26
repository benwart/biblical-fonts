"""Convert compiled COLR v0 Lectio fonts into single-color monochrome TrueType/WOFF2 fonts."""

from __future__ import annotations

from pathlib import Path

from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

from biblical_fonts.build.naming import (
    LECTIO_VENDOR_ID,
    WIN_EN_US_LANG_ID,
    WIN_PLATFORM_ID,
    WIN_UNICODE_BMP_ENC_ID,
)

FOREGROUND_COLOR_INDEX = 0xFFFF


def _is_layer_visible(color_id: int, palette0: list | None) -> bool:
    """Return True if a COLR v0 layer is foreground or has non-zero alpha in Palette 0."""
    if color_id == FOREGROUND_COLOR_INDEX or palette0 is None:
        return True
    if 0 <= color_id < len(palette0):
        return bool(palette0[color_id].alpha > 0)
    return False


def _update_monochrome_names(
    font: TTFont,
    family_name: str,
    postscript_name: str,
) -> None:
    """Update family/PostScript name records while preserving copyright and OFL records."""
    name_table = font["name"]
    subfamily = (
        name_table.getName(
            2, WIN_PLATFORM_ID, WIN_UNICODE_BMP_ENC_ID, WIN_EN_US_LANG_ID
        )
    )
    subfamily_str = subfamily.toUnicode() if subfamily is not None else "Regular"

    old_unique = name_table.getName(
        3, WIN_PLATFORM_ID, WIN_UNICODE_BMP_ENC_ID, WIN_EN_US_LANG_ID
    )
    old_ps = name_table.getName(
        6, WIN_PLATFORM_ID, WIN_UNICODE_BMP_ENC_ID, WIN_EN_US_LANG_ID
    )
    if (
        old_unique is not None
        and old_ps is not None
        and old_ps.toUnicode() in old_unique.toUnicode()
    ):
        unique_id = old_unique.toUnicode().replace(old_ps.toUnicode(), postscript_name)
    else:
        unique_id = f"0.100;{LECTIO_VENDOR_ID};{postscript_name}"

    updates: dict[int, str] = {
        1: family_name,
        3: unique_id,
        4: f"{family_name} {subfamily_str}",
        6: postscript_name,
        16: family_name,
        17: subfamily_str,
    }
    for name_id, value in updates.items():
        name_table.setName(
            value,
            name_id,
            WIN_PLATFORM_ID,
            WIN_UNICODE_BMP_ENC_ID,
            WIN_EN_US_LANG_ID,
        )


def build_monochrome_font(
    color_ttf_path: Path,
    out_ttf_path: Path,
    out_woff2_path: Path,
    family_name: str,
    postscript_name: str,
) -> tuple[Path, Path]:
    """Flatten COLR v0 layers into single-color glyf outlines and save .ttf + .woff2."""
    font = TTFont(color_ttf_path)
    try:
        if "COLR" in font:
            palette0 = (
                font["CPAL"].palettes[0]
                if "CPAL" in font and font["CPAL"].palettes
                else None
            )
            glyph_set = font.getGlyphSet()
            flattened: dict[str, object] = {}

            for glyph_name, layers in font["COLR"].ColorLayers.items():
                pen = TTGlyphPen(None)
                seen_layers: set[str] = set()
                for layer in layers:
                    if not _is_layer_visible(layer.colorID, palette0):
                        continue
                    if layer.name in seen_layers:
                        continue
                    seen_layers.add(layer.name)
                    rec = DecomposingRecordingPen(glyph_set)
                    glyph_set[layer.name].draw(rec)
                    rec.replay(pen)
                flattened[glyph_name] = pen.glyph()

            glyf = font["glyf"]
            hmtx = font["hmtx"]
            for glyph_name, merged_glyph in flattened.items():
                glyf[glyph_name] = merged_glyph
                glyf[glyph_name].recalcBounds(glyf)
                advance_width, _ = hmtx[glyph_name]
                lsb = merged_glyph.xMin if merged_glyph.numberOfContours != 0 else 0
                hmtx[glyph_name] = (advance_width, lsb)

            del font["COLR"]

        if "CPAL" in font:
            del font["CPAL"]

        _update_monochrome_names(font, family_name, postscript_name)

        out_ttf_path.parent.mkdir(parents=True, exist_ok=True)
        out_woff2_path.parent.mkdir(parents=True, exist_ok=True)

        font.flavor = None
        font.save(out_ttf_path)
    finally:
        font.close()

    woff2_font = TTFont(out_ttf_path)
    try:
        woff2_font.flavor = "woff2"
        woff2_font.save(out_woff2_path)
    finally:
        woff2_font.close()

    return out_ttf_path, out_woff2_path
