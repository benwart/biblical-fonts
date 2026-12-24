"""Dataclass schema definitions for Phase 1 pronunciation rules and test corpora."""

from __future__ import annotations

from dataclasses import dataclass, field

SCHEMA_VERSION = 1

VALID_LANGUAGES = frozenset({"greek", "hebrew", "latin"})
VALID_SCRIPTS = frozenset({"grek", "hebr", "latn"})
VALID_DIRECTIONS = frozenset({"ltr", "rtl"})
VALID_TRADITIONS = frozenset({"erasmian", "standard_academic", "ecclesiastical"})
VALID_NORMALIZATIONS = frozenset({"NFC", "HEBREW_CCC"})
VALID_COLOR_ROLES = frozenset(
    {
        "accent_primary",
        "accent_secondary",
        "accent_vowel",
        "accent_consonant",
        "muted_silent",
        "stress_highlight",
    }
)
VALID_PLACEMENT_ZONES = frozenset(
    {"above", "below", "inline_tint", "mark_tint", "below_shifted"}
)
VALID_FEA_FEATURES = frozenset({"calt", "ccmp", "ss01"})
VALID_FEA_LOOKUP_TYPES = frozenset(
    {"chaining_contextual", "single", "ligature", "ignore_only"}
)
VALID_TIERS = frozenset({1, 2, 3})


class SpecValidationError(ValueError):
    """Raised when a rules.yaml or corpus.yaml file violates the frozen schema."""


@dataclass(frozen=True)
class RuleMetadata:
    language: str
    script: str
    direction: str
    tradition: str
    base_font: str
    normalization: str
    word_chars_class: str


@dataclass(frozen=True)
class CueDef:
    id: str
    label: str
    ipa: str
    category: str
    color_role: str
    placement_zone: str
    description: str = ""


@dataclass(frozen=True)
class FeaMapping:
    feature: str
    lookup_type: str
    lookup_group: str


@dataclass(frozen=True)
class ContextualRule:
    id: str
    tier: int
    priority: int
    category: str
    match: tuple[str, ...]
    cue: str | None
    fea_mapping: FeaMapping
    left_context: tuple[str, ...] = ()
    right_context: tuple[str, ...] = ()
    not_left: tuple[tuple[str, ...], ...] = ()
    not_right: tuple[tuple[str, ...], ...] = ()
    ignore_classes: tuple[str, ...] = ()
    notes: str = ""


@dataclass(frozen=True)
class ExceptionAnnotation:
    substring: str
    category: str
    cue: str | None
    occurrence: int = 1


@dataclass(frozen=True)
class ExceptionRule:
    id: str
    word: str
    annotations: tuple[ExceptionAnnotation, ...]
    prefix_match: bool = False
    case_insensitive: bool = True
    ignore_classes: tuple[str, ...] = ()
    notes: str = ""


@dataclass(frozen=True)
class RuleSpec:
    schema_version: int
    metadata: RuleMetadata
    classes: dict[str, tuple[str, ...]]
    expanded_classes: dict[str, frozenset[str]]
    cues: dict[str, CueDef]
    exceptions: tuple[ExceptionRule, ...]
    rules: tuple[ContextualRule, ...]


@dataclass(frozen=True)
class CorpusMetadata:
    language: str
    tradition: str
    rules_ref: str


@dataclass(frozen=True)
class ExpectedCue:
    substring: str
    cue_id: str
    expected_label: str
    occurrence: int = 1


@dataclass(frozen=True)
class ForbiddenCue:
    substring: str
    cue_id: str
    occurrence: int = 1


@dataclass(frozen=True)
class TestCase:
    id: str
    description: str
    text: str
    normalization_check: bool
    expected_cues: tuple[ExpectedCue, ...]
    forbidden_cues: tuple[ForbiddenCue, ...] = ()
    exhaustive: bool = False
    source: str | None = None


@dataclass(frozen=True)
class CorpusSpec:
    schema_version: int
    metadata: CorpusMetadata
    passages: tuple[TestCase, ...]
    edge_cases: tuple[TestCase, ...] = field(default_factory=tuple)
