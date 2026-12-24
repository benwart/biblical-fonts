"""Pronunciation rule specification loader, validator, and reference evaluator."""

from biblical_fonts.specs.evaluator import (
    CaseResult,
    EmittedCue,
    evaluate,
    normalize_text,
    verify_corpus,
    verify_test_case,
)
from biblical_fonts.specs.loader import load_corpus, load_rules
from biblical_fonts.specs.schema import (
    ContextualRule,
    CorpusMetadata,
    CorpusSpec,
    CueDef,
    ExceptionAnnotation,
    ExceptionRule,
    ExpectedCue,
    FeaMapping,
    ForbiddenCue,
    RuleMetadata,
    RuleSpec,
    SpecValidationError,
    TestCase,
)

__all__ = [
    "CaseResult",
    "ContextualRule",
    "CorpusMetadata",
    "CorpusSpec",
    "CueDef",
    "EmittedCue",
    "ExceptionAnnotation",
    "ExceptionRule",
    "ExpectedCue",
    "FeaMapping",
    "ForbiddenCue",
    "RuleMetadata",
    "RuleSpec",
    "SpecValidationError",
    "TestCase",
    "evaluate",
    "load_corpus",
    "load_rules",
    "normalize_text",
    "verify_corpus",
    "verify_test_case",
]
