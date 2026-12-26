"""Compile specs/greek/rules.yaml into OpenType FEA (ccmp + calt) and glyph specs."""

from __future__ import annotations

import unicodedata

from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.ttLib import TTFont

from biblical_fonts.build.colr_builder import CueGlyphSpec
from biblical_fonts.specs.schema import RuleSpec

_SPEC_CLASSES = (
    "ALPHA_PLAIN",
    "EPSILON_PLAIN",
    "ETA_PLAIN",
    "OMICRON_PLAIN",
    "UPSILON_PLAIN",
    "DIPHTHONG_IOTA",
    "DIPHTHONG_UPSILON",
    "GAMMA",
    "KAPPA",
    "XI",
    "CHI",
    "ROUGH_BREATHING_VOWEL",
    "ROUGH_RHO",
    "SMOOTH_BREATHING_CHAR",
)

_DIPHTHONG_SPECS = (
    ("ALPHA_PLAIN", "DIPHTHONG_IOTA", "ALPHA_DIPH_AI", "diphthong_ai"),
    ("EPSILON_PLAIN", "DIPHTHONG_IOTA", "EPSILON_DIPH_EI", "diphthong_ei"),
    ("OMICRON_PLAIN", "DIPHTHONG_IOTA", "OMICRON_DIPH_OI", "diphthong_oi"),
    ("UPSILON_PLAIN", "DIPHTHONG_IOTA", "UPSILON_DIPH_UI", "diphthong_ui"),
    ("ALPHA_PLAIN", "DIPHTHONG_UPSILON", "ALPHA_DIPH_AU", "diphthong_au"),
    ("EPSILON_PLAIN", "DIPHTHONG_UPSILON", "EPSILON_DIPH_EU", "diphthong_eu"),
    ("ETA_PLAIN", "DIPHTHONG_UPSILON", "ETA_DIPH_HU", "diphthong_hu"),
    ("OMICRON_PLAIN", "DIPHTHONG_UPSILON", "OMICRON_DIPH_OU", "diphthong_ou"),
)

_GAMMA_NASAL_SPECS = (
    ("GAMMA", "GAMMA_NASAL_GG", "gamma_nasal_gg"),
    ("KAPPA", "GAMMA_NASAL_GK", "gamma_nasal_gk"),
    ("XI", "GAMMA_NASAL_GX", "gamma_nasal_gx"),
    ("CHI", "GAMMA_NASAL_GCH", "gamma_nasal_gch"),
)

_VOWEL_CLASSES = (
    ("EPSILON_ALL", "vowel_short_e"),
    ("OMICRON_ALL", "vowel_short_o"),
    ("ETA_ALL", "vowel_long_eta"),
    ("OMEGA_ALL", "vowel_long_omega"),
    ("DICHRONOUS_MACRON", "vowel_long_macron"),
    ("DICHRONOUS_BREVE", "vowel_short_breve"),
)

_DEFAULT_VOWEL_MAP: dict[str, str] = {
    "α": "base_alpha",
    "Α": "base_alpha",
    "ι": "base_iota",
    "Ι": "base_iota",
    "υ": "base_upsilon",
    "Υ": "base_upsilon",
}

_DEFAULT_CONSONANT_SPECS: tuple[tuple[tuple[str, ...], str], ...] = (
    (("β", "Β"), "base_beta"),
    (("γ", "Γ"), "base_gamma"),
    (("δ", "Δ"), "base_delta"),
    (("ζ", "Ζ"), "base_zeta"),
    (("θ", "Θ"), "base_theta"),
    (("κ", "Κ"), "base_kappa"),
    (("λ", "Λ"), "base_lambda"),
    (("μ", "Μ"), "base_mu"),
    (("ν", "Ν"), "base_nu"),
    (("ξ", "Ξ"), "base_xi"),
    (("π", "Π"), "base_pi"),
    (("ρ", "Ρ", "ῤ"), "base_rho"),
    (("σ", "ς", "Σ"), "base_sigma"),
    (("τ", "Τ"), "base_tau"),
    (("φ", "Φ"), "base_phi"),
    (("χ", "Χ"), "base_chi"),
    (("ψ", "Ψ"), "base_psi"),
)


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


StackedPair = tuple[str, str, str, tuple[str, ...]]


def _compute_stacked_pairs(
    cls_fn,
) -> tuple[list[StackedPair], list[StackedPair]]:
    """Compute (base, src, dst, cues) tuples for grk_subscripts and grk_vowels."""
    rough_set = set(cls_fn("ROUGH_BREATHING_VOWEL"))
    smooth_set = set(cls_fn("SMOOTH_BREATHING_CHAR"))
    subscript_list = cls_fn("IOTA_SUBSCRIPT_VOWEL")
    subscript_set = set(subscript_list)

    subscript_pairs: list[tuple[str, str, str, tuple[str, ...]]] = []
    for base in subscript_list:
        if base in rough_set:
            src = f"{base}.rough_breathing"
            cues: tuple[str, ...] = ("rough_breathing", "iota_subscript_silent")
        elif base in smooth_set:
            src = f"{base}.smooth_breathing"
            cues = ("smooth_breathing", "iota_subscript_silent")
        else:
            src = base
            cues = ("iota_subscript_silent",)
        dst = f"{src}.iota_subscript_silent"
        subscript_pairs.append((base, src, dst, cues))

    vowel_pairs: list[tuple[str, str, str, tuple[str, ...]]] = []
    for cls_name, cue_id in _VOWEL_CLASSES:
        for base in cls_fn(cls_name):
            prior: list[str] = []
            if base in rough_set:
                prior.append("rough_breathing")
            elif base in smooth_set:
                prior.append("smooth_breathing")
            if base in subscript_set:
                prior.append("iota_subscript_silent")
            src = base if not prior else f"{base}.{'.'.join(prior)}"
            dst = f"{src}.{cue_id}"
            vowel_pairs.append((base, src, dst, (*prior, cue_id)))

    return subscript_pairs, vowel_pairs


def _compute_default_pairs(
    rules: RuleSpec,
    cmap: dict[int, str],
    cls_fn,
) -> tuple[list[StackedPair], list[StackedPair]]:
    """Compute (base, src, dst, cues) tuples for grk_default_vowels and grk_default_consonants."""
    rough_set = set(cls_fn("ROUGH_BREATHING_VOWEL"))
    smooth_set = set(cls_fn("SMOOTH_BREATHING_CHAR"))
    subscript_set = set(cls_fn("IOTA_SUBSCRIPT_VOWEL"))
    excluded_vowels = set(_expand_class_ordered(rules, "DICHRONOUS_MACRON")) | set(
        _expand_class_ordered(rules, "DICHRONOUS_BREVE")
    )

    default_vowel_pairs: list[StackedPair] = []
    seen_vowel_src: set[str] = set()
    for ch in _expand_class_ordered(rules, "WORD_CHAR"):
        if ch in excluded_vowels:
            continue
        base_letter = unicodedata.normalize("NFD", ch)[0]
        cue_id = _DEFAULT_VOWEL_MAP.get(base_letter)
        if cue_id is None:
            continue
        base = cmap.get(ord(ch))
        if base is None:
            raise ValueError(f"Character {ch!r} (U+{ord(ch):04X}) missing from font cmap")
        prior: list[str] = []
        if base in rough_set:
            prior.append("rough_breathing")
        elif base in smooth_set:
            prior.append("smooth_breathing")
        if base in subscript_set:
            prior.append("iota_subscript_silent")
        src = base if not prior else f"{base}.{'.'.join(prior)}"
        if src in seen_vowel_src:
            continue
        seen_vowel_src.add(src)
        dst = f"{src}.{cue_id}"
        default_vowel_pairs.append((base, src, dst, (*prior, cue_id)))

    default_consonant_pairs: list[StackedPair] = []
    for chars, cue_id in _DEFAULT_CONSONANT_SPECS:
        for base in _chars_to_glyphs(chars, cmap):
            prior_cues: tuple[str, ...] = ("smooth_breathing",) if base in smooth_set else ()
            src = f"{base}.smooth_breathing" if prior_cues else base
            dst = f"{src}.{cue_id}"
            default_consonant_pairs.append((base, src, dst, (*prior_cues, cue_id)))

    return default_vowel_pairs, default_consonant_pairs


def collect_greek_glyph_specs(font: TTFont, rules: RuleSpec) -> list[CueGlyphSpec]:
    """Return every substituted glyph required by the Greek OpenType feature pipeline."""
    cmap = font.getBestCmap()

    def cls(name: str) -> list[str]:
        return _chars_to_glyphs(_expand_class_ordered(rules, name), cmap)

    specs: list[CueGlyphSpec] = []
    seen: set[str] = set()

    def add(base: str, target: str, cues: tuple[str, ...]) -> None:
        if target not in seen:
            specs.append(CueGlyphSpec(base_glyph=base, target_glyph=target, cues=cues))
            seen.add(target)

    # Lookup 1: Diphthongs
    for first_cls, _second_cls, _target_cls, cue_id in _DIPHTHONG_SPECS:
        for g in cls(first_cls):
            add(g, f"{g}.{cue_id}", (cue_id,))

    # Lookup 2: Gamma-nasals
    for _next_cls, _target_cls, cue_id in _GAMMA_NASAL_SPECS:
        for g in cls("GAMMA"):
            add(g, f"{g}.{cue_id}", (cue_id,))

    # Lookup 3: Breathings
    for g in cls("ROUGH_BREATHING_VOWEL"):
        add(g, f"{g}.rough_breathing", ("rough_breathing",))
    for g in cls("ROUGH_RHO"):
        add(g, f"{g}.rough_rho", ("rough_rho",))
    for g in cls("SMOOTH_BREATHING_CHAR"):
        add(g, f"{g}.smooth_breathing", ("smooth_breathing",))

    # Lookups 4 & 5: Subscripts + Vowels (including dual and triple-stacked variants)
    subscript_pairs, vowel_pairs = _compute_stacked_pairs(cls)
    for base, _src, dst, cues in subscript_pairs:
        add(base, dst, cues)
    for base, _src, dst, cues in vowel_pairs:
        add(base, dst, cues)

    # Lookups 6 & 7: Default single-letter vowels & consonants
    default_vowel_pairs, default_consonant_pairs = _compute_default_pairs(rules, cmap, cls)
    for base, _src, dst, cues in default_vowel_pairs:
        add(base, dst, cues)
    for base, _src, dst, cues in default_consonant_pairs:
        add(base, dst, cues)

    return specs


def generate_greek_fea(font: TTFont, rules: RuleSpec) -> str:
    """Generate deterministic OpenType FEA source from specs/greek/rules.yaml."""
    cmap = font.getBestCmap()

    def cls(name: str) -> list[str]:
        return _chars_to_glyphs(_expand_class_ordered(rules, name), cmap)

    def suf(glyphs: list[str], suffix: str) -> list[str]:
        return [f"{g}.{suffix}" for g in glyphs]

    lines: list[str] = [
        "languagesystem DFLT dflt;",
        "languagesystem grek dflt;",
        "",
    ]

    for cls_name in _SPEC_CLASSES:
        lines.append(_fmt_class(cls_name, cls(cls_name)))

    lines.append("")
    # Diphthong target classes
    for first_cls, _second_cls, target_cls, cue_id in _DIPHTHONG_SPECS:
        lines.append(_fmt_class(target_cls, suf(cls(first_cls), cue_id)))

    # Gamma-nasal target classes
    gamma_glyphs = cls("GAMMA")
    for _next_cls, target_cls, cue_id in _GAMMA_NASAL_SPECS:
        lines.append(_fmt_class(target_cls, suf(gamma_glyphs, cue_id)))

    # Breathing target classes
    lines.extend(
        [
            _fmt_class(
                "ROUGH_BREATHING_VOWEL_DST",
                suf(cls("ROUGH_BREATHING_VOWEL"), "rough_breathing"),
            ),
            _fmt_class("ROUGH_RHO_DST", suf(cls("ROUGH_RHO"), "rough_rho")),
            _fmt_class(
                "SMOOTH_BREATHING_CHAR_DST",
                suf(cls("SMOOTH_BREATHING_CHAR"), "smooth_breathing"),
            ),
        ]
    )

    # Stacked subscript & vowel classes
    subscript_pairs, vowel_pairs = _compute_stacked_pairs(cls)
    default_vowel_pairs, default_consonant_pairs = _compute_default_pairs(rules, cmap, cls)
    iota_default_src = [src for _b, src, _d, cues in default_vowel_pairs if cues[-1] == "base_iota"]
    upsilon_default_src = [
        src for _b, src, _d, cues in default_vowel_pairs if cues[-1] == "base_upsilon"
    ]

    lines.extend(
        [
            _fmt_class("SUBSCRIPT_SRC", [src for _b, src, _d, _c in subscript_pairs]),
            _fmt_class("SUBSCRIPT_DST", [dst for _b, _s, dst, _c in subscript_pairs]),
            _fmt_class("VOWEL_CUE_SRC", [src for _b, src, _d, _c in vowel_pairs]),
            _fmt_class("VOWEL_CUE_DST", [dst for _b, _s, dst, _c in vowel_pairs]),
            _fmt_class(
                "DIPHTHONG_IOTA_CLAIMED",
                [
                    f"@{target_cls}"
                    for _f, second_cls, target_cls, _c in _DIPHTHONG_SPECS
                    if second_cls == "DIPHTHONG_IOTA"
                ],
            ),
            _fmt_class(
                "DIPHTHONG_UPSILON_CLAIMED",
                [
                    f"@{target_cls}"
                    for _f, second_cls, target_cls, _c in _DIPHTHONG_SPECS
                    if second_cls == "DIPHTHONG_UPSILON"
                ],
            ),
            _fmt_class("IOTA_DEFAULT_SRC", iota_default_src),
            _fmt_class("UPSILON_DEFAULT_SRC", upsilon_default_src),
            _fmt_class("DEFAULT_VOWEL_SRC", [src for _b, src, _d, _c in default_vowel_pairs]),
            _fmt_class("DEFAULT_VOWEL_DST", [dst for _b, _s, dst, _c in default_vowel_pairs]),
            _fmt_class(
                "GAMMA_NASAL_CLAIMED",
                [f"@{target_cls}" for _n, target_cls, _c in _GAMMA_NASAL_SPECS],
            ),
            _fmt_class("GAMMA_NASAL_SECOND", ["@GAMMA", "@KAPPA", "@XI", "@CHI"]),
            _fmt_class(
                "DEFAULT_CONSONANT_SRC", [src for _b, src, _d, _c in default_consonant_pairs]
            ),
            _fmt_class(
                "DEFAULT_CONSONANT_DST", [dst for _b, _s, dst, _c in default_consonant_pairs]
            ),
            "",
        ]
    )

    # Feature ccmp: Polytonic NFD -> NFC composition sorted descending (4 -> 3 -> 2)
    ccmp_entries: list[tuple[tuple[str, ...], str]] = []
    seen_nfd: set[tuple[str, ...]] = set()
    for ch in sorted(rules.expanded_classes["WORD_CHAR"]):
        nfd = unicodedata.normalize("NFD", ch)
        if len(nfd) < 2 or ord(ch) not in cmap:
            continue
        nfd_glyphs = tuple(cmap[ord(c)] for c in nfd if ord(c) in cmap)
        if len(nfd_glyphs) != len(nfd) or nfd_glyphs in seen_nfd:
            continue
        seen_nfd.add(nfd_glyphs)
        ccmp_entries.append((nfd_glyphs, cmap[ord(ch)]))

    ccmp_entries.sort(key=lambda item: (-len(item[0]), item[0]))
    lines.append("feature ccmp {")
    for nfd_glyphs, nfc_glyph in ccmp_entries:
        lines.append(f"  sub {' '.join(nfd_glyphs)} by {nfc_glyph};")
    lines.append("} ccmp;")
    lines.append("")

    # Feature calt: Ordered contextual lookups
    lines.append("feature calt {")
    lines.append("  lookup grk_diphthongs {")
    for first_cls, second_cls, target_cls, _cue_id in _DIPHTHONG_SPECS:
        lines.append(f"    sub @{first_cls}' @{second_cls} by @{target_cls};")
    lines.append("  } grk_diphthongs;")
    lines.append("")

    lines.append("  lookup grk_gamma_nasals {")
    for next_cls, target_cls, _cue_id in _GAMMA_NASAL_SPECS:
        lines.append(f"    sub @GAMMA' @{next_cls} by @{target_cls};")
    lines.append("  } grk_gamma_nasals;")
    lines.append("")

    lines.extend(
        [
            "  lookup grk_breathings {",
            "    sub @ROUGH_BREATHING_VOWEL by @ROUGH_BREATHING_VOWEL_DST;",
            "    sub @ROUGH_RHO by @ROUGH_RHO_DST;",
            "    sub @SMOOTH_BREATHING_CHAR by @SMOOTH_BREATHING_CHAR_DST;",
            "  } grk_breathings;",
            "",
            "  lookup grk_subscripts {",
            "    sub @SUBSCRIPT_SRC by @SUBSCRIPT_DST;",
            "  } grk_subscripts;",
            "",
            "  lookup grk_vowels {",
            "    sub @VOWEL_CUE_SRC by @VOWEL_CUE_DST;",
            "  } grk_vowels;",
            "",
            "  lookup grk_default_vowels {",
            "    ignore sub @DIPHTHONG_IOTA_CLAIMED @IOTA_DEFAULT_SRC';",
            "    ignore sub @DIPHTHONG_UPSILON_CLAIMED @UPSILON_DEFAULT_SRC';",
            "    sub @DEFAULT_VOWEL_SRC' by @DEFAULT_VOWEL_DST;",
            "  } grk_default_vowels;",
            "",
            "  lookup grk_default_consonants {",
            "    ignore sub @GAMMA_NASAL_CLAIMED @GAMMA_NASAL_SECOND';",
            "    sub @DEFAULT_CONSONANT_SRC' by @DEFAULT_CONSONANT_DST;",
            "  } grk_default_consonants;",
            "} calt;",
            "",
        ]
    )

    return "\n".join(lines)


def compile_greek_fea(font: TTFont, rules: RuleSpec) -> str:
    """Compile generated FEA into font GSUB table and return the FEA source."""
    fea_source = generate_greek_fea(font, rules)
    addOpenTypeFeaturesFromString(font, fea_source, tables=["GSUB"])
    return fea_source
