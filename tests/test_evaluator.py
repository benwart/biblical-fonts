"""Unit tests for the deterministic pronunciation rule evaluator."""

from __future__ import annotations

import unicodedata

from biblical_fonts.specs.evaluator import evaluate, normalize_text
from biblical_fonts.specs.loader import validate_rules_data


def _build_spec(
    *,
    normalization: str = "NFC",
    classes: dict | None = None,
    cues: dict | None = None,
    exceptions: list | None = None,
    rules: list | None = None,
):
    return validate_rules_data(
        {
            "schema_version": 1,
            "metadata": {
                "language": "latin" if normalization == "NFC" else "hebrew",
                "script": "latn" if normalization == "NFC" else "hebr",
                "direction": "ltr" if normalization == "NFC" else "rtl",
                "tradition": (
                    "ecclesiastical" if normalization == "NFC" else "standard_academic"
                ),
                "base_font": "Source Serif 4" if normalization == "NFC" else "Noto Serif Hebrew",
                "normalization": normalization,
                "word_chars_class": "@WORD_CHAR",
            },
            "classes": classes
            or {
                "FRONT": ["e", "i"],
                "WORD_CHAR": ["a", "b", "c", "e", "h", "i", "l", "n", "s", "t", "u"],
            },
            "cues": cues
            or {
                "c_ch": {
                    "label": "ch",
                    "ipa": "/tʃ/",
                    "category": "consonant",
                    "color_role": "accent_consonant",
                    "placement_zone": "above",
                },
                "sc_sh": {
                    "label": "sh",
                    "ipa": "/ʃ/",
                    "category": "consonant",
                    "color_role": "accent_consonant",
                    "placement_zone": "above",
                },
                "stress": {
                    "label": "stress",
                    "ipa": "ˈ",
                    "category": "stress",
                    "color_role": "stress_highlight",
                    "placement_zone": "mark_tint",
                },
                "h_k": {
                    "label": "k",
                    "ipa": "/k/",
                    "category": "consonant",
                    "color_role": "accent_consonant",
                    "placement_zone": "above",
                },
                "h_silent": {
                    "label": "silent",
                    "ipa": "",
                    "category": "consonant",
                    "color_role": "muted_silent",
                    "placement_zone": "inline_tint",
                },
            },
            "exceptions": exceptions or [],
            "rules": rules or [],
        }
    )


def test_priority_and_per_category_conflict_slots() -> None:
    """Higher-priority consonant rule claims span; orthogonal category still fires."""
    spec = _build_spec(
        rules=[
            {
                "id": "r_c_low",
                "tier": 2,
                "priority": 30,
                "category": "consonant",
                "match": ["c"],
                "right_context": ["@FRONT"],
                "cue": "c_ch",
                "fea_mapping": {
                    "feature": "calt",
                    "lookup_type": "chaining_contextual",
                    "lookup_group": "g",
                },
            },
            {
                "id": "r_sc_high",
                "tier": 2,
                "priority": 10,
                "category": "consonant",
                "match": ["s", "c"],
                "right_context": ["@FRONT"],
                "cue": "sc_sh",
                "fea_mapping": {
                    "feature": "calt",
                    "lookup_type": "chaining_contextual",
                    "lookup_group": "g",
                },
            },
            {
                "id": "r_stress_orthogonal",
                "tier": 1,
                "priority": 50,
                "category": "stress",
                "match": ["c"],
                "cue": "stress",
                "fea_mapping": {
                    "feature": "calt",
                    "lookup_type": "single",
                    "lookup_group": "s",
                },
            },
        ]
    )
    cues = evaluate(spec, "sce")
    assert [(c.substring, c.cue_id) for c in cues] == [
        ("sc", "sc_sh"),
        ("c", "stress"),
    ]


def test_null_cue_suppresses_lower_priority_rule() -> None:
    spec = _build_spec(
        rules=[
            {
                "id": "r_suppress",
                "tier": 2,
                "priority": 10,
                "category": "consonant",
                "match": ["c"],
                "left_context": ["s"],
                "cue": None,
                "fea_mapping": {
                    "feature": "calt",
                    "lookup_type": "ignore_only",
                    "lookup_group": "g",
                },
            },
            {
                "id": "r_c_front",
                "tier": 2,
                "priority": 20,
                "category": "consonant",
                "match": ["c"],
                "right_context": ["@FRONT"],
                "cue": "c_ch",
                "fea_mapping": {
                    "feature": "calt",
                    "lookup_type": "chaining_contextual",
                    "lookup_group": "g",
                },
            },
        ]
    )
    assert evaluate(spec, "sce") == ()
    assert [c.cue_id for c in evaluate(spec, "ce")] == ["c_ch"]


def test_exception_longest_match_prefix_and_suppression() -> None:
    spec = _build_spec(
        exceptions=[
            {
                "id": "exc_nihil",
                "word": "nihil",
                "prefix_match": True,
                "case_insensitive": True,
                "annotations": [{"substring": "h", "category": "consonant", "cue": "h_k"}],
            },
            {
                "id": "exc_nihilus_suppress",
                "word": "nihilus",
                "prefix_match": False,
                "case_insensitive": True,
                "annotations": [{"substring": "h", "category": "consonant", "cue": None}],
            },
        ],
        rules=[
            {
                "id": "r_h_silent",
                "tier": 2,
                "priority": 50,
                "category": "consonant",
                "match": ["h"],
                "cue": "h_silent",
                "fea_mapping": {
                    "feature": "calt",
                    "lookup_type": "single",
                    "lookup_group": "g",
                },
            }
        ],
    )
    assert [c.cue_id for c in evaluate(spec, "Nihil")] == ["h_k"]
    assert [c.cue_id for c in evaluate(spec, "nihila")] == ["h_k"]
    # Longer exact exception 'nihilus' wins over shorter prefix 'nihil' and suppresses h
    assert evaluate(spec, "nihilus") == ()
    assert [c.cue_id for c in evaluate(spec, "ha")] == ["h_silent"]


def test_hebrew_ccc_normalization_and_ignore_classes() -> None:
    # Presentation form U+FB2A (SHIN WITH SHIN DOT) decomposes and CCC-sorts identically
    pres = "\uFB2A\u05BC\u05B8"  # shin+dot, dagesh(21), qamats(18)
    decomposed = "ש\u05B8\u05BC\u05C1"  # shin, qamats(18), dagesh(21), shin_dot(24)
    assert normalize_text(pres, "HEBREW_CCC") == normalize_text(decomposed, "HEBREW_CCC")
    assert normalize_text(unicodedata.normalize("NFC", decomposed), "HEBREW_CCC") == (
        normalize_text(unicodedata.normalize("NFD", decomposed), "HEBREW_CCC")
    )

    spec = _build_spec(
        normalization="HEBREW_CCC",
        classes={
            "TE_AMIM": ["\u0596"],
            "WORD_CHAR": ["ח", "כ", "\u05B8", "\u05B0", "\u0596"],
        },
        cues={
            "qamats_qatan": {
                "label": "o",
                "ipa": "/o/",
                "category": "qamats",
                "color_role": "accent_vowel",
                "placement_zone": "mark_tint",
            }
        },
        rules=[
            {
                "id": "heb_qq",
                "tier": 2,
                "priority": 20,
                "category": "qamats",
                "match": ["\u05B8"],
                "right_context": ["כ", "\u05B0"],
                "ignore_classes": ["@TE_AMIM"],
                "cue": "qamats_qatan",
                "fea_mapping": {
                    "feature": "calt",
                    "lookup_type": "chaining_contextual",
                    "lookup_group": "heb_q",
                },
            }
        ],
    )
    # Te'amim mark U+0596 sits between qamats and kaf, yet rule must still fire
    cues = evaluate(spec, "ח\u05B8\u0596כ\u05B0")
    assert len(cues) == 1
    assert cues[0].cue_id == "qamats_qatan"
    assert cues[0].substring == "\u05B8"
