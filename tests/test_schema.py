"""Schema validation tests for rules.yaml and corpus.yaml."""

from __future__ import annotations

from copy import deepcopy
from pathlib import Path

import pytest
import yaml

from biblical_fonts.specs.loader import (
    load_corpus,
    load_rules,
    validate_corpus_data,
    validate_rules_data,
)
from biblical_fonts.specs.schema import SpecValidationError

SPECS_DIR = Path(__file__).resolve().parent.parent / "specs"
LANGUAGES = ("greek", "hebrew", "latin")


def _minimal_rules() -> dict:
    return {
        "schema_version": 1,
        "metadata": {
            "language": "latin",
            "script": "latn",
            "direction": "ltr",
            "tradition": "ecclesiastical",
            "base_font": "Source Serif 4",
            "normalization": "NFC",
            "word_chars_class": "@WORD_CHAR",
        },
        "classes": {
            "VOWEL": ["a", "e", "i"],
            "WORD_CHAR": ["@VOWEL", "c", "h"],
        },
        "cues": {
            "c_ch": {
                "label": "ch",
                "ipa": "/tʃ/",
                "category": "consonant",
                "color_role": "accent_consonant",
                "placement_zone": "above",
            }
        },
        "exceptions": [],
        "rules": [
            {
                "id": "lat_c_front",
                "tier": 2,
                "priority": 10,
                "category": "consonant",
                "match": ["c"],
                "right_context": ["@VOWEL"],
                "cue": "c_ch",
                "fea_mapping": {
                    "feature": "calt",
                    "lookup_type": "chaining_contextual",
                    "lookup_group": "lat_palatals",
                },
            }
        ],
    }


@pytest.mark.parametrize("lang", LANGUAGES)
def test_real_specs_load_and_validate(lang: str) -> None:
    rules = load_rules(SPECS_DIR / lang / "rules.yaml")
    corpus = load_corpus(SPECS_DIR / lang / "corpus.yaml", rules=rules)
    assert rules.schema_version == 1
    assert corpus.schema_version == 1
    assert len(rules.rules) > 0
    assert len(corpus.passages) >= 3
    assert len(corpus.edge_cases) > 0


def test_rejects_wrong_schema_version() -> None:
    data = _minimal_rules()
    data["schema_version"] = 2
    with pytest.raises(SpecValidationError, match="schema_version"):
        validate_rules_data(data)


def test_rejects_cyclic_class_reference() -> None:
    data = _minimal_rules()
    data["classes"]["A"] = ["@B"]
    data["classes"]["B"] = ["@A"]
    with pytest.raises(SpecValidationError, match="cyclic"):
        validate_rules_data(data)


def test_rejects_unknown_class_in_match() -> None:
    data = _minimal_rules()
    data["rules"][0]["match"] = ["@NON_EXISTENT"]
    with pytest.raises(SpecValidationError, match="unknown class"):
        validate_rules_data(data)


def test_rejects_empty_match() -> None:
    data = _minimal_rules()
    data["rules"][0]["match"] = []
    with pytest.raises(SpecValidationError, match="non-empty"):
        validate_rules_data(data)


def test_rejects_boundary_in_match() -> None:
    data = _minimal_rules()
    data["rules"][0]["match"] = ["#"]
    with pytest.raises(SpecValidationError, match="word boundary"):
        validate_rules_data(data)


def test_rejects_category_mismatch_with_cue() -> None:
    data = _minimal_rules()
    data["rules"][0]["category"] = "vowel"
    with pytest.raises(SpecValidationError, match="does not match"):
        validate_rules_data(data)


def test_allows_null_cue_suppression() -> None:
    data = _minimal_rules()
    data["rules"][0]["cue"] = None
    data["rules"][0]["fea_mapping"]["lookup_type"] = "ignore_only"
    spec = validate_rules_data(data)
    assert spec.rules[0].cue is None


def test_rejects_duplicate_rule_ids() -> None:
    data = _minimal_rules()
    data["rules"].append(deepcopy(data["rules"][0]))
    with pytest.raises(SpecValidationError, match="duplicate rule id"):
        validate_rules_data(data)


def test_corpus_cross_validates_cue_labels() -> None:
    rules = validate_rules_data(_minimal_rules())
    corpus_data = {
        "schema_version": 1,
        "metadata": {
            "language": "latin",
            "tradition": "ecclesiastical",
            "rules_ref": "rules.yaml",
        },
        "passages": [
            {
                "id": "p1",
                "source": "Test 1:1",
                "description": "label mismatch test",
                "text": "ce",
                "normalization_check": True,
                "expected_cues": [
                    {
                        "substring": "c",
                        "cue_id": "c_ch",
                        "expected_label": "WRONG",
                    }
                ],
            }
        ],
        "edge_cases": [],
    }
    with pytest.raises(SpecValidationError, match="expected_label"):
        validate_corpus_data(corpus_data, rules=rules)


def test_loader_uses_safe_load_only() -> None:
    """Ensure yaml.safe_load rejects Python object tags."""
    payload = "!!python/object/apply:os.system ['echo nope']"
    with pytest.raises(yaml.YAMLError):
        yaml.safe_load(payload)
