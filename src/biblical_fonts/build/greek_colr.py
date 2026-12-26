"""Micro cue synthesis, COLR v0 / CPAL v1, GPOS propagation, and metrics for Lectio Greek."""

from __future__ import annotations

import copy
import math

from fontTools.colorLib.builder import buildCOLR, buildCPAL
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

from biblical_fonts.build.colr_builder import (
    CUE_ACCENT_INDEX,
    FOREGROUND_COLOR_INDEX,
    LECTIO_CPAL_PALETTES,
    MUTED_SILENT_INDEX,
    PALETTE_TYPES,
    CueGlyphSpec,
    _add_glyph_to_font,
    _propagate_gpos_kerning_and_gdef,
)

GREEK_MICRO_CUE_SCALE = 0.34
GREEK_MICRO_CUE_TRACKING = 24

UNIFORM_ABOVE_BASELINE_Y = 2040
UNIFORM_SMOOTH_DOT_Y = 2040
UNIFORM_SUBSCRIPT_BAR_TOP_Y = -650
UNIFORM_BELOW_BASELINE_Y = -1320

SMOOTH_DOT_RADIUS = 58
SUBSCRIPT_BAR_HEIGHT = 54

ABOVE_TEXT_CUES = frozenset(
    {
        "rough_breathing",
        "rough_rho",
        "gamma_nasal_gg",
        "gamma_nasal_gk",
        "gamma_nasal_gx",
        "gamma_nasal_gch",
    }
)

DIGRAPH_CUES = frozenset(
    {
        "diphthong_ai",
        "diphthong_ei",
        "diphthong_oi",
        "diphthong_ui",
        "diphthong_au",
        "diphthong_eu",
        "diphthong_hu",
        "diphthong_ou",
        "gamma_nasal_gg",
        "gamma_nasal_gk",
        "gamma_nasal_gx",
        "gamma_nasal_gch",
    }
)

MUTED_GEOMETRIC_CUES = frozenset({"smooth_breathing", "iota_subscript_silent"})

GREEK_CUE_TEXT_LABELS: dict[str, str] = {
    "diphthong_ai": "eye",
    "diphthong_ei": "ay",
    "diphthong_oi": "oy",
    "diphthong_ui": "wee",
    "diphthong_au": "ow",
    "diphthong_eu": "eu",
    "diphthong_hu": "ay-oo",
    "diphthong_ou": "oo",
    "rough_breathing": "h",
    "rough_rho": "rh",
    "gamma_nasal_gg": "ng-g",
    "gamma_nasal_gk": "ng-k",
    "gamma_nasal_gx": "ng-ks",
    "gamma_nasal_gch": "ng-kh",
    "vowel_short_e": "eh",
    "vowel_short_o": "o",
    "vowel_long_eta": "ay",
    "vowel_long_omega": "oh",
    "vowel_long_macron": "long",
    "vowel_short_breve": "short",
    "base_alpha": "a",
    "base_iota": "i",
    "base_upsilon": "u",
    "base_beta": "b",
    "base_gamma": "g",
    "base_delta": "d",
    "base_zeta": "dz",
    "base_theta": "th",
    "base_kappa": "k",
    "base_lambda": "l",
    "base_mu": "m",
    "base_nu": "n",
    "base_xi": "ks",
    "base_pi": "p",
    "base_rho": "r",
    "base_sigma": "s",
    "base_tau": "t",
    "base_phi": "f",
    "base_chi": "kh",
    "base_psi": "ps",
}


def _build_greek_micro_text_glyph(
    font: TTFont,
    label: str,
    center_x: float,
    baseline_y: float,
):
    cmap = font.getBestCmap()
    glyph_set = font.getGlyphSet()
    hmtx = font["hmtx"]

    char_glyphs = [cmap[ord(ch)] for ch in label]
    total_width = 0.0
    for idx, gname in enumerate(char_glyphs):
        total_width += hmtx[gname][0] * GREEK_MICRO_CUE_SCALE
        if idx < len(char_glyphs) - 1:
            total_width += GREEK_MICRO_CUE_TRACKING

    cursor_x = center_x - total_width / 2.0
    pen = TTGlyphPen(None)
    for idx, gname in enumerate(char_glyphs):
        rec = DecomposingRecordingPen(glyph_set)
        glyph_set[gname].draw(rec)
        rec.replay(
            TransformPen(
                pen,
                (
                    GREEK_MICRO_CUE_SCALE,
                    0,
                    0,
                    GREEK_MICRO_CUE_SCALE,
                    round(cursor_x),
                    round(baseline_y),
                ),
            )
        )
        cursor_x += hmtx[gname][0] * GREEK_MICRO_CUE_SCALE
        if idx < len(char_glyphs) - 1:
            cursor_x += GREEK_MICRO_CUE_TRACKING

    return pen.glyph()


def _build_rect_glyph(x0: float, y0: float, x1: float, y1: float):
    pen = TTGlyphPen(None)
    pen.moveTo((round(x0), round(y0)))
    pen.lineTo((round(x0), round(y1)))
    pen.lineTo((round(x1), round(y1)))
    pen.lineTo((round(x1), round(y0)))
    pen.closePath()
    return pen.glyph()


def _build_smooth_dot_glyph(center_x: float, bottom_y: float):
    r = SMOOTH_DOT_RADIUS
    d = round(r * 0.42)
    cx = round(center_x)
    cy = round(bottom_y + r)
    pen = TTGlyphPen(None)
    pen.moveTo((cx - d, cy - r))
    pen.lineTo((cx - r, cy - d))
    pen.lineTo((cx - r, cy + d))
    pen.lineTo((cx - d, cy + r))
    pen.lineTo((cx + d, cy + r))
    pen.lineTo((cx + r, cy + d))
    pen.lineTo((cx + r, cy - d))
    pen.lineTo((cx + d, cy - r))
    pen.closePath()
    return pen.glyph()


def _create_greek_cue_layer_glyph(
    font: TTFont,
    base_glyph: str,
    cue_id: str,
) -> str:
    layer_name = f"cue.{base_glyph}.{cue_id}"
    if layer_name in font["glyf"]:
        return layer_name

    glyf = font["glyf"]
    base_width, _ = font["hmtx"][base_glyph]

    center_x = round(base_width * 0.9) if cue_id in DIGRAPH_CUES else base_width / 2.0

    if cue_id == "smooth_breathing":
        glyph = _build_smooth_dot_glyph(center_x, float(UNIFORM_SMOOTH_DOT_Y))
    elif cue_id == "iota_subscript_silent":
        bar_w = min(320, max(160, round(base_width * 0.32)))
        top_y = float(UNIFORM_SUBSCRIPT_BAR_TOP_Y)
        glyph = _build_rect_glyph(
            center_x - bar_w / 2.0,
            top_y - SUBSCRIPT_BAR_HEIGHT,
            center_x + bar_w / 2.0,
            top_y,
        )
    elif cue_id in ABOVE_TEXT_CUES:
        glyph = _build_greek_micro_text_glyph(
            font, GREEK_CUE_TEXT_LABELS[cue_id], center_x, float(UNIFORM_ABOVE_BASELINE_Y)
        )
    else:
        glyph = _build_greek_micro_text_glyph(
            font, GREEK_CUE_TEXT_LABELS[cue_id], center_x, float(UNIFORM_BELOW_BASELINE_Y)
        )

    glyph.recalcBounds(glyf)
    lsb = glyph.xMin if glyph.numberOfContours != 0 else 0
    _add_glyph_to_font(font, layer_name, glyph, base_width, lsb)
    return layer_name


def _propagate_gpos_markbase(font: TTFont, specs: list[CueGlyphSpec]) -> None:
    """Propagate GPOS MarkBasePos base entries from base glyphs to cued clones."""
    if "GPOS" not in font:
        return
    gpos = font["GPOS"].table
    if not gpos.LookupList:
        return

    base_to_targets: dict[str, list[str]] = {}
    for spec in specs:
        base_to_targets.setdefault(spec.base_glyph, []).append(spec.target_glyph)

    glyph_order_idx = {g: i for i, g in enumerate(font.getGlyphOrder())}
    for lookup in gpos.LookupList.Lookup:
        for raw_st in lookup.SubTable:
            st = getattr(raw_st, "ExtSubTable", raw_st)
            if type(st).__name__ != "MarkBasePos" or st.Format != 1:
                continue
            records_by_base = dict(
                zip(st.BaseCoverage.glyphs, st.BaseArray.BaseRecord, strict=True)
            )
            changed = False
            for base, targets in base_to_targets.items():
                if base in records_by_base:
                    for target in targets:
                        if target not in records_by_base:
                            records_by_base[target] = copy.deepcopy(records_by_base[base])
                            changed = True
            if changed:
                sorted_bases = sorted(records_by_base.keys(), key=glyph_order_idx.__getitem__)
                st.BaseCoverage.glyphs = sorted_bases
                st.BaseArray.BaseRecord = [records_by_base[g] for g in sorted_bases]
                st.BaseArray.BaseCount = len(sorted_bases)


def _update_greek_vertical_metrics(font: TTFont) -> None:
    glyf = font["glyf"]
    max_y = 0
    min_y = 0
    for glyph_name in font.getGlyphOrder():
        if not glyph_name.startswith("cue."):
            continue
        glyph = glyf[glyph_name]
        if glyph.numberOfContours != 0:
            glyph.recalcBounds(glyf)
            if glyph.yMax > max_y:
                max_y = glyph.yMax
            if glyph.yMin < min_y:
                min_y = glyph.yMin

    os2 = font["OS/2"]
    target_asc = max(os2.sTypoAscender, 2650, math.ceil((max_y + 80) / 50) * 50)
    target_desc = min(os2.sTypoDescender, -1600, -math.ceil((abs(min_y) + 80) / 50) * 50)

    os2.version = max(os2.version, 4)
    os2.sTypoAscender = target_asc
    os2.sTypoDescender = target_desc
    os2.usWinAscent = max(os2.usWinAscent, target_asc)
    os2.usWinDescent = max(os2.usWinDescent, abs(target_desc))
    os2.sTypoLineGap = 0
    os2.fsSelection |= 1 << 7  # USE_TYPO_METRICS

    font["hhea"].ascender = target_asc
    font["hhea"].descender = target_desc
    font["hhea"].lineGap = 0


def build_greek_cue_glyphs_and_color_tables(font: TTFont, specs: list[CueGlyphSpec]) -> None:
    """Create substituted Greek glyphs, two-lane cue layers, COLR v0, CPAL v1, and metrics."""
    glyf = font["glyf"]
    hmtx = font["hmtx"]
    color_glyphs: dict[str, list[tuple[str, int]]] = {}

    for spec in specs:
        base_width, base_lsb = hmtx[spec.base_glyph]
        cloned = copy.deepcopy(glyf[spec.base_glyph])
        _add_glyph_to_font(font, spec.target_glyph, cloned, base_width, base_lsb)

        if not spec.cues:
            continue

        layers: list[tuple[str, int]] = [(spec.base_glyph, FOREGROUND_COLOR_INDEX)]
        for cue_id in spec.cues:
            layer_name = _create_greek_cue_layer_glyph(font, spec.base_glyph, cue_id)
            color_idx = (
                MUTED_SILENT_INDEX if cue_id in MUTED_GEOMETRIC_CUES else CUE_ACCENT_INDEX
            )
            layers.append((layer_name, color_idx))
        color_glyphs[spec.target_glyph] = layers

    font["COLR"] = buildCOLR(color_glyphs, version=0)
    font["CPAL"] = buildCPAL(LECTIO_CPAL_PALETTES, paletteTypes=PALETTE_TYPES)
    _propagate_gpos_kerning_and_gdef(font, specs)
    _propagate_gpos_markbase(font, specs)
    _update_greek_vertical_metrics(font)
