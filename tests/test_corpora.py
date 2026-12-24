"""Full corpus verification across Greek, Hebrew, and Latin specs."""

from __future__ import annotations

from pathlib import Path

import pytest

from biblical_fonts.specs.evaluator import verify_test_case
from biblical_fonts.specs.loader import load_corpus, load_rules

SPECS_DIR = Path(__file__).resolve().parent.parent / "specs"
LANGUAGES = ("greek", "hebrew", "latin")


def _collect_cases():
    params = []
    for lang in LANGUAGES:
        rules = load_rules(SPECS_DIR / lang / "rules.yaml")
        corpus = load_corpus(SPECS_DIR / lang / "corpus.yaml", rules=rules)
        for case in (*corpus.passages, *corpus.edge_cases):
            params.append(pytest.param(rules, case, id=f"{lang}:{case.id}"))
    return params


@pytest.mark.parametrize(("rules", "case"), _collect_cases())
def test_corpus_case(rules, case) -> None:
    result = verify_test_case(rules, case)
    assert result.passed, f"{case.id} failed:\n" + "\n".join(f"  - {e}" for e in result.errors)
