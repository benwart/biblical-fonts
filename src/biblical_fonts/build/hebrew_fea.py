"""Compile specs/hebrew/rules.yaml into HarfBuzz-RTL OpenType FEA (ccmp + calt)."""

from __future__ import annotations

import copy
import unicodedata

from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.ttLib import TTFont

from biblical_fonts.build.hebrew_colr import HebrewCueGlyphSpec
from biblical_fonts.specs.schema import RuleSpec

_HEBREW_PRES_START = 0xFB1D
_HEBREW_PRES_END = 0xFB4F

_BASE_CLASS_ORDER = (
    "CONSONANT",
    "BEGADKEFAT_6",
    "NON_BEGADKEFAT_CHAZAK",
    "CLOSING_CONSONANT_MAQAF",
    "FURTIVE_GUTTURAL_BARE",
    "HATEF",
    "SHORT_VOWEL",
    "LONG_VOWEL",
    "SHIN_SIN_DOT",
    "TE_AMIM",
)

# Optional mark prefixes between a consonant and sheva in HarfBuzz logical order:
# CONSONANT -> SHIN/SIN DOT? -> DAGESH? -> VOWEL/SHEVA -> METEG?
_OPT_PRE_VOWEL_MARKS: tuple[tuple[str, ...], ...] = (
    (),
    ("@SHIN_SIN_DOT",),
    ("uni05BC",),
    ("@SHIN_SIN_DOT", "uni05BC"),
)

# Default phonetic cues for all 24 non-begadkefat / fallback Hebrew consonants
# (shortcut: mater lectionis yod after hiriq/tsere keeps 'y'; suppress in future phase if desired)
_DEFAULT_CONSONANT_CUES: tuple[tuple[int, str], ...] = (
    (0x05D0, "base_alef"),
    (0x05D2, "base_gimel"),
    (0x05D3, "base_dalet"),
    (0x05D4, "base_he"),
    (0x05D5, "base_vav"),
    (0x05D6, "base_zayin"),
    (0x05D7, "base_het"),
    (0x05D8, "base_tet"),
    (0x05D9, "base_yod"),
    (0x05DA, "base_final_kaf"),
    (0x05DC, "base_lamed"),
    (0x05DD, "base_final_mem"),
    (0x05DE, "base_mem"),
    (0x05DF, "base_final_nun"),
    (0x05E0, "base_nun"),
    (0x05E1, "base_samekh"),
    (0x05E2, "base_ayin"),
    (0x05E3, "base_final_pe"),
    (0x05E5, "base_final_tsadi"),
    (0x05E6, "base_tsadi"),
    (0x05E7, "base_qof"),
    (0x05E8, "base_resh"),
    (0x05E9, "base_shin"),
    (0x05EA, "base_tav"),
)

# Default phonetic cues for all remaining niqqud vowel marks
_DEFAULT_NIQQUD_CUES: tuple[tuple[int, str], ...] = (
    (0x05B1, "base_hataf_segol"),
    (0x05B2, "base_hataf_patah"),
    (0x05B3, "base_hataf_qamats"),
    (0x05B4, "base_hiriq"),
    (0x05B5, "base_tsere"),
    (0x05B6, "base_segol"),
    (0x05B7, "base_patah"),
    (0x05B8, "base_qamats"),
    (0x05B9, "base_holam"),
    (0x05BA, "base_holam"),
    (0x05BB, "base_qubuts"),
)

# Upstream ccmp/alt niqqud glyphs that also receive default vowel cues
_EXTRA_NIQQUD_GLYPH_CUES: tuple[tuple[str, str], ...] = (
    ("uni05B1200D05BD", "base_hataf_segol"),
    ("uni05B2200D05BD", "base_hataf_patah"),
    ("uni05B3200D05BD", "base_hataf_qamats"),
    ("uni05B4.alt", "base_hiriq"),
)


def _format_dy_tag(dy: int) -> str:
    """Format a signed GPOS Y-offset delta as a valid OpenType FEA identifier suffix."""
    return f"neg{-dy}" if dy < 0 else str(dy)


def get_gpos_mark_y_offsets(font: TTFont, mark_glyph: str) -> dict[str, int]:
    """Return {base_glyph: baseY - markY} for Hebrew consonants with non-zero MarkBasePos dy."""
    if "GPOS" not in font or not font["GPOS"].table.LookupList:
        return {}
    cmap = font.getBestCmap()
    hebrew_consonants = {cmap[cp] for cp in range(0x05D0, 0x05EB) if cp in cmap}
    offsets: dict[str, int] = {}
    for lookup in font["GPOS"].table.LookupList.Lookup:
        for raw_st in lookup.SubTable:
            st = getattr(raw_st, "ExtSubTable", raw_st)
            if type(st).__name__ != "MarkBasePos" or st.Format != 1:
                continue
            mrecs = dict(zip(st.MarkCoverage.glyphs, st.MarkArray.MarkRecord, strict=True))
            if mark_glyph not in mrecs:
                continue
            mark_rec = mrecs[mark_glyph]
            mark_class = mark_rec.Class
            mark_y = mark_rec.MarkAnchor.YCoordinate
            brecs = dict(zip(st.BaseCoverage.glyphs, st.BaseArray.BaseRecord, strict=True))
            for base_g in hebrew_consonants:
                if base_g in brecs:
                    base_anchor = brecs[base_g].BaseAnchor[mark_class]
                    if base_anchor is not None:
                        dy = base_anchor.YCoordinate - mark_y
                        if dy != 0:
                            offsets[base_g] = dy
    return offsets


def _spoken_kafsofit_mark_pairs(font: TTFont) -> list[tuple[str, str]]:
    """Return (base_mark_glyph, cue_id) pairs for Lookup 1 spoken marks needing kaf-sofit comp."""
    cmap = font.getBestCmap()
    glyph_order = set(font.getGlyphOrder())

    def g(cp: int) -> str:
        return cmap[cp]

    pairs: list[tuple[str, str]] = [
        (g(0x05B0), "sheva_vocal"),
        (g(0x05B1), "base_hataf_segol"),
        (g(0x05B2), "base_hataf_patah"),
        (g(0x05B3), "base_hataf_qamats"),
        (g(0x05B4), "base_hiriq"),
        (g(0x05B5), "base_tsere"),
        (g(0x05B6), "base_segol"),
        (g(0x05B7), "base_patah"),
        (g(0x05B8), "qamats_qatan"),
        (g(0x05B8), "qamats_gadol"),
        (g(0x05B8), "base_qamats"),
        (g(0x05C7), "qamats_qatan"),
        (g(0x05BB), "base_qubuts"),
    ]
    for extra_g, cue_id in _EXTRA_NIQQUD_GLYPH_CUES:
        if extra_g != "uni05B4.alt" and extra_g in glyph_order:
            pairs.append((extra_g, cue_id))
    return pairs


def _hb_mark_rank(ch: str) -> int:
    """Return HarfBuzz hb-ot-shape-complex-hebrew modified combining rank."""
    cp = ord(ch)
    if cp in (0x05C1, 0x05C2):  # shin/sin dot
        return 1
    if cp == 0x05BC:  # dagesh / mappiq / shureq
        return 2
    if (0x05B0 <= cp <= 0x05BB) or cp == 0x05C7:  # vowels & sheva
        return 3
    if cp == 0x05BD:  # meteg
        return 4
    if cp == 0x05BF:  # rafe
        return 5
    return 6


def to_harfbuzz_logical_order(text: str, te_amim: frozenset[str] = frozenset()) -> str:
    """Decompose Presentation Forms, optionally strip te'amim, and sort marks to HarfBuzz order."""
    expanded: list[str] = []
    for ch in text:
        cp = ord(ch)
        if _HEBREW_PRES_START <= cp <= _HEBREW_PRES_END:
            expanded.extend(unicodedata.normalize("NFD", ch))
        else:
            expanded.append(ch)

    if te_amim:
        expanded = [ch for ch in expanded if ch not in te_amim]

    result: list[str] = []
    i = 0
    n = len(expanded)
    while i < n:
        if unicodedata.combining(expanded[i]) == 0:
            result.append(expanded[i])
            i += 1
        else:
            j = i
            while j < n and unicodedata.combining(expanded[j]) > 0:
                j += 1
            marks = expanded[i:j]
            marks.sort(key=_hb_mark_rank)
            result.extend(marks)
            i = j
    return "".join(result)


def _chars_to_glyphs(chars: list[str] | tuple[str, ...], cmap: dict[int, str]) -> list[str]:
    glyphs: list[str] = []
    seen: set[str] = set()
    for ch in chars:
        gname = cmap.get(ord(ch))
        if gname is None:
            raise ValueError(f"Character {ch!r} (U+{ord(ch):04X}) missing from font cmap")
        if gname not in seen:
            glyphs.append(gname)
            seen.add(gname)
    return glyphs


def _expand_class_ordered(rules: RuleSpec, name: str) -> list[str]:
    out: list[str] = []
    seen: set[str] = set()
    for entry in rules.classes[name]:
        if entry.startswith("@"):
            for item in _expand_class_ordered(rules, entry[1:]):
                if item not in seen:
                    out.append(item)
                    seen.add(item)
        else:
            if entry not in seen:
                out.append(entry)
                seen.add(entry)
    return out


def _fmt_class(name: str, glyphs: list[str]) -> str:
    return f"@{name} = [{' '.join(glyphs)}];"


def _dedupe(items: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for item in items:
        if item not in seen:
            out.append(item)
            seen.add(item)
    return out


def collect_hebrew_glyph_specs(font: TTFont) -> list[HebrewCueGlyphSpec]:
    """Return every substituted glyph required by the Lectio Hebrew OpenType pipeline."""
    cmap = font.getBestCmap()
    glyph_order = set(font.getGlyphOrder())

    def g(cp: int) -> str:
        name = cmap.get(cp)
        if name is None:
            raise ValueError(f"Missing required Hebrew codepoint U+{cp:04X}")
        return name

    specs: list[HebrewCueGlyphSpec] = [
        # Contextual marks (GDEF Class 3)
        HebrewCueGlyphSpec(g(0x05B0), f"{g(0x05B0)}.sheva_vocal", "sheva_vocal", True),
        HebrewCueGlyphSpec(g(0x05B0), f"{g(0x05B0)}.sheva_silent", "sheva_silent", True),
        HebrewCueGlyphSpec(g(0x05B0), f"{g(0x05B0)}.suppressed", None, True),
        HebrewCueGlyphSpec(g(0x05B8), f"{g(0x05B8)}.qamats_qatan", "qamats_qatan", True),
        HebrewCueGlyphSpec(g(0x05B8), f"{g(0x05B8)}.qamats_gadol", "qamats_gadol", True),
        HebrewCueGlyphSpec(g(0x05B8), f"{g(0x05B8)}.suppressed", None, True),
        HebrewCueGlyphSpec(g(0x05C7), f"{g(0x05C7)}.qamats_qatan", "qamats_qatan", True),
        HebrewCueGlyphSpec(g(0x05BC), f"{g(0x05BC)}.dagesh_chazak", "dagesh_chazak", True),
        HebrewCueGlyphSpec(g(0x05BC), f"{g(0x05BC)}.base_shuruq", "base_shuruq", True),
        HebrewCueGlyphSpec(g(0x05C1), f"{g(0x05C1)}.shin_sh", "shin_sh", True),
        HebrewCueGlyphSpec(g(0x05C2), f"{g(0x05C2)}.sin_s", "sin_s", True),
        HebrewCueGlyphSpec(g(0x05B7), f"{g(0x05B7)}.furtive_patah", "furtive_patah", True),
    ]

    # Default niqqud vowel marks
    # Holam (05B9/05BA) anchors at the top-left of non-vav consonants (xo ~ 0), so shift
    # holam-haser cues rightward (+250) under the consonant center and holam-male (+29) under vav.
    for cp, cue_id in _DEFAULT_NIQQUD_CUES:
        base_g = g(cp)
        if cue_id == "base_holam":
            specs.append(
                HebrewCueGlyphSpec(
                    base_g, f"{base_g}.{cue_id}", cue_id, True, center_x_override=250.0
                )
            )
            specs.append(
                HebrewCueGlyphSpec(
                    base_g, f"{base_g}.{cue_id}.vav", cue_id, True, center_x_override=29.0
                )
            )
        else:
            specs.append(HebrewCueGlyphSpec(base_g, f"{base_g}.{cue_id}", cue_id, True))
    for extra_g, cue_id in _EXTRA_NIQQUD_GLYPH_CUES:
        if extra_g in glyph_order:
            specs.append(HebrewCueGlyphSpec(extra_g, f"{extra_g}.{cue_id}", cue_id, True))

    # GPOS Lookup 1 compensation for spoken below-niqqud marks on final kaf (uni05DA)
    kafsofit_dy = get_gpos_mark_y_offsets(font, g(0x05B8)).get(g(0x05DA), 0)
    if kafsofit_dy != 0:
        for base_g, cue_id in _spoken_kafsofit_mark_pairs(font):
            specs.append(
                HebrewCueGlyphSpec(
                    base_g,
                    f"{base_g}.{cue_id}.kafsofit",
                    cue_id,
                    True,
                    y_offset_comp=kafsofit_dy,
                )
            )

    # GPOS Lookup 3 compensation for dagesh_chazak per-base Y deltas
    chazak_offsets = get_gpos_mark_y_offsets(font, g(0x05BC))
    for dy in sorted(set(chazak_offsets.values())):
        tag = _format_dy_tag(dy)
        specs.append(
            HebrewCueGlyphSpec(
                g(0x05BC),
                f"{g(0x05BC)}.dagesh_chazak.dy_{tag}",
                "dagesh_chazak",
                True,
                y_offset_comp=dy,
            )
        )

    # Contextual consonants (GDEF Class 1)
    specs.extend(
        [
            HebrewCueGlyphSpec(
                g(0x05D1), f"{g(0x05D1)}.begadkefat_hard_b", "begadkefat_hard_b", False
            ),
            HebrewCueGlyphSpec(
                g(0x05D1), f"{g(0x05D1)}.begadkefat_soft_v", "begadkefat_soft_v", False
            ),
            HebrewCueGlyphSpec(
                g(0x05DA), f"{g(0x05DA)}.begadkefat_hard_k", "begadkefat_hard_k", False
            ),
            HebrewCueGlyphSpec(
                g(0x05DB), f"{g(0x05DB)}.begadkefat_hard_k", "begadkefat_hard_k", False
            ),
            HebrewCueGlyphSpec(
                g(0x05DB), f"{g(0x05DB)}.begadkefat_soft_kh", "begadkefat_soft_kh", False
            ),
            HebrewCueGlyphSpec(
                g(0x05E4), f"{g(0x05E4)}.begadkefat_hard_p", "begadkefat_hard_p", False
            ),
            HebrewCueGlyphSpec(
                g(0x05E4), f"{g(0x05E4)}.begadkefat_soft_f", "begadkefat_soft_f", False
            ),
            HebrewCueGlyphSpec(g(0x05D0), f"{g(0x05D0)}.quiescent_alef", "quiescent_alef", False),
            HebrewCueGlyphSpec(g(0x05D4), f"{g(0x05D4)}.silent_final_he", "silent_final_he", False),
        ]
    )

    # Default consonants (GDEF Class 1)
    for cp, cue_id in _DEFAULT_CONSONANT_CUES:
        base_g = g(cp)
        specs.append(HebrewCueGlyphSpec(base_g, f"{base_g}.{cue_id}", cue_id, False))

    return specs


def _find_nth_char_index(word: str, target_ch: str, occurrence: int) -> int:
    found = 0
    for idx, ch in enumerate(word):
        if ch == target_ch:
            found += 1
            if found == occurrence:
                return idx
    raise ValueError(f"Character {target_ch!r} occurrence {occurrence} not found in {word!r}")


def _emit_exception_lookups(
    rules: RuleSpec,
    cmap: dict[int, str],
) -> tuple[list[str], list[str]]:
    """Return (helper_single_sub_lookups, exception_calt_lookup_lines)."""
    te_amim = rules.expanded_classes["TE_AMIM"]

    # Named single-sub helper lookups invoked from chaining contextual exception rules
    helper_map: dict[tuple[str, str], str] = {
        ("uni05B8", "qamats_qatan"): "heb_sub_qamats_qatan",
        ("uni05B8", "qamats_gadol"): "heb_sub_qamats_gadol",
        ("uni05B8", "suppressed"): "heb_sub_qamats_suppressed",
        ("uni05B0", "sheva_vocal"): "heb_sub_sheva_vocal",
        ("uni05B0", "sheva_silent"): "heb_sub_sheva_silent",
        ("uni05B0", "suppressed"): "heb_sub_sheva_suppressed",
    }

    helpers: list[str] = []
    for (src_g, suffix), lk_name in helper_map.items():
        helpers.extend(
            [
                f"lookup {lk_name} {{",
                f"  sub {src_g} by {src_g}.{suffix};",
                f"}} {lk_name};",
                "",
            ]
        )

    # Order exceptions longest normalized word first, then declaration order
    ordered_exceptions = sorted(
        enumerate(rules.exceptions),
        key=lambda item: (-len(to_harfbuzz_logical_order(item[1].word, te_amim)), item[0]),
    )

    calt_lines: list[str] = []
    for _, exc in ordered_exceptions:
        hb_word = to_harfbuzz_logical_order(exc.word, te_amim)
        glyphs = [cmap[ord(ch)] for ch in hb_word]

        # Map each annotated character index -> helper lookup name
        ann_targets: dict[int, str] = {}
        for ann in exc.annotations:
            if len(ann.substring) != 1:
                raise ValueError(f"Expected single-char annotation in {exc.id}: {ann.substring!r}")
            idx = _find_nth_char_index(hb_word, ann.substring, ann.occurrence)
            src_g = glyphs[idx]
            suffix = ann.cue if ann.cue is not None else "suppressed"
            ann_targets[idx] = helper_map[(src_g, suffix)]

        if not ann_targets:
            continue

        min_idx = min(ann_targets)
        max_idx = max(ann_targets)

        # Build ignore tokens (marking span min_idx..max_idx) and sub tokens (with inline lookups)
        ignore_tokens: list[str] = []
        sub_tokens: list[str] = []
        for i, gname in enumerate(glyphs):
            if min_idx <= i <= max_idx:
                ignore_tokens.append(f"{gname}'")
                if i in ann_targets:
                    sub_tokens.append(f"{gname}' lookup {ann_targets[i]}")
                else:
                    sub_tokens.append(f"{gname}'")
            else:
                ignore_tokens.append(gname)
                sub_tokens.append(gname)

        ign_seq = " ".join(ignore_tokens)
        sub_seq = " ".join(sub_tokens)
        calt_lines.extend(
            [
                f"  lookup {exc.id} {{",
                "    lookupflag UseMarkFilteringSet @HEB_NON_TEAMIM_MARKS;",
                f"    ignore sub @WORD_CHAR_ALL {ign_seq};",
                f"    ignore sub {ign_seq} @WORD_CHAR_ALL;",
                f"    sub {sub_seq};",
                f"  }} {exc.id};",
                "",
            ]
        )

    return helpers, calt_lines


def generate_hebrew_fea(font: TTFont, rules: RuleSpec) -> str:
    """Generate deterministic HarfBuzz-RTL OpenType FEA source from specs/hebrew/rules.yaml."""
    cmap = font.getBestCmap()
    glyph_order = set(font.getGlyphOrder())

    def cls(name: str) -> list[str]:
        return _chars_to_glyphs(_expand_class_ordered(rules, name), cmap)

    specs = collect_hebrew_glyph_specs(font)
    substituted_consonants = [s.target_glyph for s in specs if not s.is_mark]
    substituted_marks = [s.target_glyph for s in specs if s.is_mark]

    base_to_consonant_variants: dict[str, list[str]] = {}
    for s in specs:
        if not s.is_mark:
            base_to_consonant_variants.setdefault(s.base_glyph, []).append(s.target_glyph)

    qamats_all = [
        "uni05B8",
        "uni05B8.qamats_qatan",
        "uni05B8.qamats_gadol",
        "uni05B8.suppressed",
        "uni05B8.base_qamats",
    ]
    qamats_qatan_explicit_all = ["uni05C7", "uni05C7.qamats_qatan"]
    sheva_all = ["uni05B0", "uni05B0.sheva_vocal", "uni05B0.sheva_silent", "uni05B0.suppressed"]
    chazak_offsets = get_gpos_mark_y_offsets(font, "uni05BC")
    chazak_dy_glyphs = [
        f"uni05BC.dagesh_chazak.dy_{_format_dy_tag(dy)}"
        for dy in sorted(set(chazak_offsets.values()))
    ]
    dagesh_all = ["uni05BC", "uni05BC.dagesh_chazak", "uni05BC.base_shuruq", *chazak_dy_glyphs]
    shin_sin_all = ["uni05C1", "uni05C2", "uni05C1.shin_sh", "uni05C2.sin_s"]
    holam_all = [
        "uni05B9",
        "uni05BA",
        "uni05B9.base_holam",
        "uni05BA.base_holam",
        "uni05B9.base_holam.vav",
        "uni05BA.base_holam.vav",
    ]

    upstream_ccmp_marks = [
        g for g in ("uni05B1200D05BD", "uni05B2200D05BD", "uni05B3200D05BD") if g in glyph_order
    ]
    upstream_ccmp_bases = [g for g in ("uni05D505C1",) if g in glyph_order]

    any_vowel_no_sheva_all = _dedupe(
        [
            *cls("SHORT_VOWEL"),
            "uni05B7.furtive_patah",
            *cls("LONG_VOWEL"),
            *cls("HATEF"),
            *upstream_ccmp_marks,
            *qamats_all,
            *qamats_qatan_explicit_all,
        ]
    )
    any_vowel_or_sheva_all = _dedupe([*any_vowel_no_sheva_all, *sheva_all])
    heb_non_teamim_marks = _dedupe(
        [
            *any_vowel_or_sheva_all,
            *dagesh_all,
            "uni05BD",
            "uni05BF",
            *shin_sin_all,
            *substituted_marks,
        ]
    )
    consonant_all = _dedupe([*cls("CONSONANT"), *substituted_consonants, *upstream_ccmp_bases])
    word_char_all = _dedupe([*consonant_all, *heb_non_teamim_marks])

    default_consonant_src = [cmap[cp] for cp, _ in _DEFAULT_CONSONANT_CUES]
    default_consonant_dst = [f"{cmap[cp]}.{cue_id}" for cp, cue_id in _DEFAULT_CONSONANT_CUES]

    kafsofit_dy = get_gpos_mark_y_offsets(font, "uni05B8").get("uni05DA", 0)
    kafsofit_all = _dedupe(["uni05DA", *base_to_consonant_variants.get("uni05DA", [])])
    kafsofit_pairs = _spoken_kafsofit_mark_pairs(font) if kafsofit_dy != 0 else []
    below_spoken_marks = [f"{base_g}.{cue_id}" for base_g, cue_id in kafsofit_pairs]
    below_spoken_marks_kafsofit = [
        f"{base_g}.{cue_id}.kafsofit" for base_g, cue_id in kafsofit_pairs
    ]

    chazak_dy_groups: dict[int, list[str]] = {}
    for base_g, dy in sorted(chazak_offsets.items()):
        variants = _dedupe([base_g, *base_to_consonant_variants.get(base_g, [])])
        chazak_dy_groups.setdefault(dy, []).extend(variants)

    lines: list[str] = [
        "languagesystem DFLT dflt;",
        "languagesystem hebr dflt;",
        "",
    ]

    for cls_name in _BASE_CLASS_ORDER:
        lines.append(_fmt_class(cls_name, cls(cls_name)))

    lines.extend(
        [
            _fmt_class("QAMATS_ALL", qamats_all),
            _fmt_class("SHEVA_ALL", sheva_all),
            _fmt_class("DAGESH_ALL", dagesh_all),
            _fmt_class("SHIN_SIN_ALL", shin_sin_all),
            _fmt_class("HOLAM_ALL", holam_all),
            _fmt_class("ANY_VOWEL_NO_SHEVA_ALL", any_vowel_no_sheva_all),
            _fmt_class("ANY_VOWEL_OR_SHEVA_ALL", any_vowel_or_sheva_all),
            _fmt_class("HEB_NON_TEAMIM_MARKS", heb_non_teamim_marks),
            _fmt_class("CONSONANT_ALL", consonant_all),
            _fmt_class("WORD_CHAR_ALL", word_char_all),
            _fmt_class("DEFAULT_CONSONANT_SRC", default_consonant_src),
            _fmt_class("DEFAULT_CONSONANT_DST", default_consonant_dst),
        ]
    )
    if kafsofit_pairs:
        lines.extend(
            [
                _fmt_class("KAFSOFIT_ALL", kafsofit_all),
                _fmt_class("BELOW_SPOKEN_MARKS", below_spoken_marks),
                _fmt_class("BELOW_SPOKEN_MARKS_KAFSOFIT", below_spoken_marks_kafsofit),
            ]
        )
    for dy, glyphs in sorted(chazak_dy_groups.items()):
        lines.append(_fmt_class(f"CHAZAK_DY_{_format_dy_tag(dy)}", _dedupe(glyphs)))
    lines.append("")

    # Helper single-sub lookups (referenced by exception rules)
    helper_lookups, exception_lookups = _emit_exception_lookups(rules, cmap)
    lines.extend(helper_lookups)

    # Preserve upstream Noto Serif Hebrew ccmp ligatures
    lines.extend(
        [
            "feature ccmp {",
            "  lookup heb_upstream_ccmp_0 {",
            "    sub uni05D5 uni05C1 by uni05D505C1;",
            "  } heb_upstream_ccmp_0;",
            "",
            "  lookup heb_upstream_ccmp_1 {",
            "    lookupflag RightToLeft;",
            "    sub uni05B1 uni200D uni05BD by uni05B1200D05BD;",
            "    sub uni05B2 uni200D uni05BD by uni05B2200D05BD;",
            "    sub uni05B3 uni200D uni05BD by uni05B3200D05BD;",
            "  } heb_upstream_ccmp_1;",
            "} ccmp;",
            "",
        ]
    )

    lines.append("feature calt {")

    # 1. Step A: All 29 lexical exceptions (longest normalized word first)
    lines.extend(exception_lookups)

    # 2. Tier 1: Explicit U+05C7 and meteg-forced qamats gadol
    lines.extend(
        [
            "  lookup heb_qamats_t1_explicit {",
            "    lookupflag UseMarkFilteringSet @HEB_NON_TEAMIM_MARKS;",
            "    sub uni05C7 by uni05C7.qamats_qatan;",
            "  } heb_qamats_t1_explicit;",
            "",
            "  lookup heb_qamats_t1_meteg {",
            "    lookupflag UseMarkFilteringSet @HEB_NON_TEAMIM_MARKS;",
            "    sub uni05B8' uni05BD by uni05B8.qamats_gadol;",
            "  } heb_qamats_t1_meteg;",
            "",
        ]
    )

    # 3. Tier 1: Meteg-forced vocal sheva
    lines.append("  lookup heb_sheva_t1 {")
    lines.append("    lookupflag UseMarkFilteringSet @HEB_NON_TEAMIM_MARKS;")
    for opt in _OPT_PRE_VOWEL_MARKS:
        mid = f" {' '.join(opt)}" if opt else ""
        lines.append(f"    sub uni05BD @CONSONANT{mid} uni05B0' by uni05B0.sheva_vocal;")
    lines.extend(["  } heb_sheva_t1;", ""])

    # 4. Tier 2A: Qamats qatan structural contexts
    lines.extend(
        [
            "  lookup heb_qamats_t2 {",
            "    lookupflag UseMarkFilteringSet @HEB_NON_TEAMIM_MARKS;",
            "    sub uni05B8' @CLOSING_CONSONANT_MAQAF uni05BE by uni05B8.qamats_qatan;",
            "    sub uni05B8' @CONSONANT uni05B3 by uni05B8.qamats_qatan;",
            "    sub uni05B8' @CONSONANT uni05B0 by uni05B8.qamats_qatan;",
            "    sub uni05B8' @CONSONANT @SHIN_SIN_DOT uni05B0 by uni05B8.qamats_qatan;",
            "  } heb_qamats_t2;",
            "",
        ]
    )

    # 5. Tier 2B: Vocal vs. Silent Sheva (ordered by spec priority)
    lines.append("  lookup heb_sheva_t2_initial {")
    lines.append("    lookupflag UseMarkFilteringSet @HEB_NON_TEAMIM_MARKS;")
    for opt in _OPT_PRE_VOWEL_MARKS:
        mid = f" {' '.join(opt)}" if opt else ""
        lines.append(f"    ignore sub @WORD_CHAR_ALL @CONSONANT{mid} uni05B0';")
    for opt in _OPT_PRE_VOWEL_MARKS:
        mid = f" {' '.join(opt)}" if opt else ""
        lines.append(f"    sub @CONSONANT{mid} uni05B0' by uni05B0.sheva_vocal;")
    lines.extend(["  } heb_sheva_t2_initial;", ""])

    lines.extend(
        [
            "  lookup heb_sheva_t2_final {",
            "    lookupflag UseMarkFilteringSet @HEB_NON_TEAMIM_MARKS;",
            "    ignore sub uni05B0' @WORD_CHAR_ALL;",
            "    sub uni05B0' by uni05B0.sheva_silent;",
            "  } heb_sheva_t2_final;",
            "",
        ]
    )

    lines.append("  lookup heb_sheva_t2_consec_first {")
    lines.append("    lookupflag UseMarkFilteringSet @HEB_NON_TEAMIM_MARKS;")
    for opt in _OPT_PRE_VOWEL_MARKS:
        mid = f" {' '.join(opt)}" if opt else ""
        lines.append(f"    sub uni05B0' @CONSONANT{mid} uni05B0 by uni05B0.sheva_silent;")
    lines.extend(["  } heb_sheva_t2_consec_first;", ""])

    lines.append("  lookup heb_sheva_t2_consec_second {")
    lines.append("    lookupflag UseMarkFilteringSet @HEB_NON_TEAMIM_MARKS;")
    for opt in _OPT_PRE_VOWEL_MARKS:
        mid = f" {' '.join(opt)}" if opt else ""
        lines.append(f"    sub @SHEVA_ALL @CONSONANT{mid} uni05B0' by uni05B0.sheva_vocal;")
    lines.extend(["  } heb_sheva_t2_consec_second;", ""])

    lines.extend(
        [
            "  lookup heb_sheva_t2_dagesh_vocal {",
            "    lookupflag UseMarkFilteringSet @HEB_NON_TEAMIM_MARKS;",
            "    sub @NON_BEGADKEFAT_CHAZAK uni05BC uni05B0' by uni05B0.sheva_vocal;",
            "    sub @NON_BEGADKEFAT_CHAZAK @SHIN_SIN_DOT uni05BC uni05B0' by uni05B0.sheva_vocal;",
            (
                "    sub @ANY_VOWEL_NO_SHEVA_ALL @BEGADKEFAT_6 uni05BC uni05B0' "
                "by uni05B0.sheva_vocal;"
            ),
            "    sub uni05D5 uni05BC @BEGADKEFAT_6 uni05BC uni05B0' by uni05B0.sheva_vocal;",
            "  } heb_sheva_t2_dagesh_vocal;",
            "",
        ]
    )

    lines.append("  lookup heb_sheva_t2_after_long {")
    lines.append("    lookupflag UseMarkFilteringSet @HEB_NON_TEAMIM_MARKS;")
    for opt in _OPT_PRE_VOWEL_MARKS:
        mid = f" {' '.join(opt)}" if opt else ""
        lines.append(f"    sub @LONG_VOWEL @CONSONANT{mid} uni05B0' by uni05B0.sheva_vocal;")
        lines.append(f"    sub uni05D5 uni05BC @CONSONANT{mid} uni05B0' by uni05B0.sheva_vocal;")
        lines.append(f"    sub uni05B4 uni05D9 @CONSONANT{mid} uni05B0' by uni05B0.sheva_vocal;")
    lines.extend(["  } heb_sheva_t2_after_long;", ""])

    lines.append("  lookup heb_sheva_t2_after_short_or_qamats {")
    lines.append("    lookupflag UseMarkFilteringSet @HEB_NON_TEAMIM_MARKS;")
    for opt in _OPT_PRE_VOWEL_MARKS:
        mid = f" {' '.join(opt)}" if opt else ""
        lines.append(f"    sub @SHORT_VOWEL @CONSONANT{mid} uni05B0' by uni05B0.sheva_silent;")
        lines.append(f"    sub @QAMATS_ALL @CONSONANT{mid} uni05B0' by uni05B0.sheva_silent;")
    lines.extend(["  } heb_sheva_t2_after_short_or_qamats;", ""])

    # 6. Tier 2D: Dagesh chazak (run before begadkefat so consonants are still base glyphs)
    lines.extend(
        [
            "  lookup heb_dagesh {",
            "    lookupflag UseMarkFilteringSet @HEB_NON_TEAMIM_MARKS;",
            "    sub @NON_BEGADKEFAT_CHAZAK uni05BC' by uni05BC.dagesh_chazak;",
            "    sub @NON_BEGADKEFAT_CHAZAK @SHIN_SIN_DOT uni05BC' by uni05BC.dagesh_chazak;",
            "    sub uni05D5 uni05BC' @ANY_VOWEL_OR_SHEVA_ALL by uni05BC.dagesh_chazak;",
            (
                "    sub @ANY_VOWEL_NO_SHEVA_ALL @BEGADKEFAT_6 uni05BC' "
                "@ANY_VOWEL_OR_SHEVA_ALL by uni05BC.dagesh_chazak;"
            ),
            (
                "    sub @ANY_VOWEL_NO_SHEVA_ALL uni05BD @BEGADKEFAT_6 uni05BC' "
                "@ANY_VOWEL_OR_SHEVA_ALL by uni05BC.dagesh_chazak;"
            ),
            (
                "    sub uni05D5 uni05BC @BEGADKEFAT_6 uni05BC' "
                "@ANY_VOWEL_OR_SHEVA_ALL by uni05BC.dagesh_chazak;"
            ),
            "  } heb_dagesh;",
            "",
        ]
    )

    # 7. Tier 2C: Begadkefat hard vs. soft
    lines.extend(
        [
            "  lookup heb_begadkefat_hard {",
            "    lookupflag UseMarkFilteringSet @HEB_NON_TEAMIM_MARKS;",
            "    sub uni05D1' @DAGESH_ALL by uni05D1.begadkefat_hard_b;",
            "    sub uni05DB' @DAGESH_ALL by uni05DB.begadkefat_hard_k;",
            "    sub uni05E4' @DAGESH_ALL by uni05E4.begadkefat_hard_p;",
            "  } heb_begadkefat_hard;",
            "",
            "  lookup heb_begadkefat_soft {",
            "    lookupflag UseMarkFilteringSet @HEB_NON_TEAMIM_MARKS;",
            "    sub uni05D1 by uni05D1.begadkefat_soft_v;",
            "    sub uni05DB by uni05DB.begadkefat_soft_kh;",
            "    sub uni05E4 by uni05E4.begadkefat_soft_f;",
            "  } heb_begadkefat_soft;",
            "",
        ]
    )

    # 8. Tier 2E: Shin vs. Sin dots
    lines.extend(
        [
            "  lookup heb_shin_sin {",
            "    lookupflag UseMarkFilteringSet @HEB_NON_TEAMIM_MARKS;",
            "    sub uni05C1 by uni05C1.shin_sh;",
            "    sub uni05C2 by uni05C2.sin_s;",
            "  } heb_shin_sin;",
            "",
        ]
    )

    # 9. Tier 2F: Furtive patah under word-final ח, ע, or הּ
    lines.extend(
        [
            "  lookup heb_furtive_patah {",
            "    lookupflag UseMarkFilteringSet @HEB_NON_TEAMIM_MARKS;",
            "    ignore sub @FURTIVE_GUTTURAL_BARE uni05B7' @WORD_CHAR_ALL;",
            "    ignore sub uni05D4 @DAGESH_ALL uni05B7' @WORD_CHAR_ALL;",
            "    sub @FURTIVE_GUTTURAL_BARE uni05B7' by uni05B7.furtive_patah;",
            "    sub uni05D4 @DAGESH_ALL uni05B7' by uni05B7.furtive_patah;",
            "  } heb_furtive_patah;",
            "",
        ]
    )

    # 10. Tier 2G: Quiescent alef & silent final he
    lines.extend(
        [
            "  lookup heb_quiescent_alef {",
            "    lookupflag UseMarkFilteringSet @HEB_NON_TEAMIM_MARKS;",
            "    ignore sub uni05D0' @ANY_VOWEL_OR_SHEVA_ALL;",
            "    ignore sub uni05D0' @DAGESH_ALL @ANY_VOWEL_OR_SHEVA_ALL;",
            "    sub uni05D0' by uni05D0.quiescent_alef;",
            "  } heb_quiescent_alef;",
            "",
            "  lookup heb_silent_final_he {",
            "    lookupflag UseMarkFilteringSet @HEB_NON_TEAMIM_MARKS;",
            "    ignore sub uni05D4' @WORD_CHAR_ALL;",
            "    sub uni05D4' by uni05D4.silent_final_he;",
            "  } heb_silent_final_he;",
            "",
        ]
    )

    # 11. Default shuruq & holam male on vav (dagesh_chazak on vav+vowel already claimed)
    lines.extend(
        [
            "  lookup heb_default_shuruq {",
            "    lookupflag UseMarkFilteringSet @HEB_NON_TEAMIM_MARKS;",
            "    sub uni05D5 uni05BC' by uni05BC.base_shuruq;",
            "    sub uni05D5 uni05B9' by uni05B9.base_holam.vav;",
            "    sub uni05D5 uni05BA' by uni05BA.base_holam.vav;",
            "  } heb_default_shuruq;",
            "",
        ]
    )

    # 12. Default niqqud vowels (only matches unsubstituted marks)
    lines.append("  lookup heb_default_niqqud {")
    lines.append("    lookupflag UseMarkFilteringSet @HEB_NON_TEAMIM_MARKS;")
    for cp, cue_id in _DEFAULT_NIQQUD_CUES:
        base_g = cmap[cp]
        lines.append(f"    sub {base_g} by {base_g}.{cue_id};")
    for extra_g, cue_id in _EXTRA_NIQQUD_GLYPH_CUES:
        if extra_g in glyph_order:
            lines.append(f"    sub {extra_g} by {extra_g}.{cue_id};")
    lines.extend(["  } heb_default_niqqud;", ""])

    # 13. Default consonants (suppress vav on shuruq/holam male, bare shin only, hard final kaf)
    lines.extend(
        [
            "  lookup heb_default_consonants {",
            "    lookupflag UseMarkFilteringSet @HEB_NON_TEAMIM_MARKS;",
            "    ignore sub uni05D5' uni05BC.base_shuruq;",
            "    ignore sub uni05D5' @HOLAM_ALL;",
            "    ignore sub uni05E9' @SHIN_SIN_ALL;",
            "    sub uni05DA' @DAGESH_ALL by uni05DA.begadkefat_hard_k;",
            "    sub @DEFAULT_CONSONANT_SRC' by @DEFAULT_CONSONANT_DST;",
            "  } heb_default_consonants;",
            "",
        ]
    )

    # 14. GPOS Lookup 1 Y-offset compensation for spoken below-niqqud marks on final kaf
    if kafsofit_pairs:
        lines.extend(
            [
                "  lookup heb_kafsofit_y_comp {",
                "    lookupflag UseMarkFilteringSet @HEB_NON_TEAMIM_MARKS;",
                (
                    "    sub @KAFSOFIT_ALL @BELOW_SPOKEN_MARKS' "
                    "by @BELOW_SPOKEN_MARKS_KAFSOFIT;"
                ),
                (
                    "    sub @KAFSOFIT_ALL @DAGESH_ALL @BELOW_SPOKEN_MARKS' "
                    "by @BELOW_SPOKEN_MARKS_KAFSOFIT;"
                ),
                "  } heb_kafsofit_y_comp;",
                "",
            ]
        )

    # 15. GPOS Lookup 3 Y-offset compensation for dagesh_chazak on non-zero dy consonants
    if chazak_dy_groups:
        lines.append("  lookup heb_chazak_y_comp {")
        lines.append("    lookupflag UseMarkFilteringSet @HEB_NON_TEAMIM_MARKS;")
        for dy, glyphs in sorted(chazak_dy_groups.items()):
            tag = _format_dy_tag(dy)
            cls_ref = f"@CHAZAK_DY_{tag}"
            dst_g = f"uni05BC.dagesh_chazak.dy_{tag}"
            lines.append(f"    sub {cls_ref} uni05BC.dagesh_chazak' by {dst_g};")
            if "uni05E9" in glyphs:
                lines.append(f"    sub {cls_ref} @SHIN_SIN_ALL uni05BC.dagesh_chazak' by {dst_g};")
        lines.extend(["  } heb_chazak_y_comp;", ""])

    lines.extend(["} calt;", ""])

    return "\n".join(lines)


def compile_hebrew_fea(font: TTFont, rules: RuleSpec) -> str:
    """Compile generated Hebrew FEA into GSUB + GDEF MarkGlyphSetsDef, preserving GDEF classes."""
    orig_gdef = copy.deepcopy(font["GDEF"].table) if "GDEF" in font else None
    fea_source = generate_hebrew_fea(font, rules)
    addOpenTypeFeaturesFromString(font, fea_source, tables=["GSUB", "GDEF"])
    if orig_gdef is not None:
        gdef = font["GDEF"].table
        gdef.GlyphClassDef = orig_gdef.GlyphClassDef
        gdef.AttachList = orig_gdef.AttachList
        gdef.LigCaretList = orig_gdef.LigCaretList
        gdef.MarkAttachClassDef = orig_gdef.MarkAttachClassDef
    return fea_source
