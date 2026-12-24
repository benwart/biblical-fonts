"""Deterministic reference evaluator for Phase 1 pronunciation rule specs."""

from __future__ import annotations

import unicodedata
from dataclasses import dataclass

from biblical_fonts.specs.schema import (
    CorpusSpec,
    RuleSpec,
    TestCase,
)

_HEBREW_PRES_START = 0xFB1D
_HEBREW_PRES_END = 0xFB4F


@dataclass(frozen=True)
class EmittedCue:
    start: int
    end: int
    substring: str
    cue_id: str
    label: str
    category: str
    rule_id: str


@dataclass(frozen=True)
class CaseResult:
    case_id: str
    passed: bool
    errors: tuple[str, ...]
    emitted: tuple[EmittedCue, ...]


def normalize_text(text: str, mode: str) -> str:
    """Normalize input text according to spec metadata.normalization."""
    if mode == "NFC":
        return unicodedata.normalize("NFC", text)
    if mode == "HEBREW_CCC":
        # 1. Decompose Hebrew Presentation Forms (U+FB1D-FB4F) via NFD
        expanded_chars: list[str] = []
        for ch in text:
            cp = ord(ch)
            if _HEBREW_PRES_START <= cp <= _HEBREW_PRES_END:
                expanded_chars.extend(unicodedata.normalize("NFD", ch))
            else:
                expanded_chars.append(ch)
        # 2. Stably sort each contiguous run of combining marks by Unicode CCC
        result: list[str] = []
        i = 0
        n = len(expanded_chars)
        while i < n:
            if unicodedata.combining(expanded_chars[i]) == 0:
                result.append(expanded_chars[i])
                i += 1
            else:
                j = i
                while j < n and unicodedata.combining(expanded_chars[j]) > 0:
                    j += 1
                marks = expanded_chars[i:j]
                marks.sort(key=unicodedata.combining)
                result.extend(marks)
                i = j
        return "".join(result)
    raise ValueError(f"Unsupported normalization mode: {mode!r}")


def _ignored_char_set(spec: RuleSpec, ignore_classes: tuple[str, ...]) -> frozenset[str]:
    if not ignore_classes:
        return frozenset()
    ignored: set[str] = set()
    for ref in ignore_classes:
        ignored.update(spec.expanded_classes[ref[1:]])
    return frozenset(ignored)


def _filter_stream(text: str, ignored: frozenset[str]) -> tuple[list[int], list[str]]:
    if not ignored:
        return list(range(len(text))), list(text)
    indices: list[int] = []
    chars: list[str] = []
    for idx, ch in enumerate(text):
        if ch not in ignored:
            indices.append(idx)
            chars.append(ch)
    return indices, chars


def _match_forward(
    chars: list[str],
    start: int,
    tokens: tuple[str, ...],
    expanded_classes: dict[str, frozenset[str]],
    word_chars: frozenset[str],
) -> int | None:
    """Match token sequence forward from `start`, returning end index or None."""
    pos = start
    n = len(chars)
    for tok in tokens:
        if tok == "#":
            if pos == n:
                continue
            if chars[pos] not in word_chars:
                pos += 1
                continue
            return None
        if tok.startswith("@"):
            members = expanded_classes[tok[1:]]
            if pos < n and chars[pos] in members:
                pos += 1
                continue
            # Fallback for any multi-char class members
            matched_len = None
            for member in members:
                mlen = len(member)
                if mlen > 1 and pos + mlen <= n and "".join(chars[pos : pos + mlen]) == member:
                    matched_len = mlen
                    break
            if matched_len is not None:
                pos += matched_len
                continue
            return None
        tlen = len(tok)
        if pos + tlen <= n and "".join(chars[pos : pos + tlen]) == tok:
            pos += tlen
            continue
        return None
    return pos


def _match_backward(
    chars: list[str],
    end: int,
    tokens: tuple[str, ...],
    expanded_classes: dict[str, frozenset[str]],
    word_chars: frozenset[str],
) -> bool:
    """Match token sequence immediately before index `end`."""
    pos = end
    for tok in reversed(tokens):
        if tok == "#":
            if pos == 0:
                continue
            if chars[pos - 1] not in word_chars:
                pos -= 1
                continue
            return False
        if tok.startswith("@"):
            members = expanded_classes[tok[1:]]
            if pos > 0 and chars[pos - 1] in members:
                pos -= 1
                continue
            matched_len = None
            for member in members:
                mlen = len(member)
                if mlen > 1 and pos - mlen >= 0 and "".join(chars[pos - mlen : pos]) == member:
                    matched_len = mlen
                    break
            if matched_len is not None:
                pos -= matched_len
                continue
            return False
        tlen = len(tok)
        if pos - tlen >= 0 and "".join(chars[pos - tlen : pos]) == tok:
            pos -= tlen
            continue
        return False
    return True


def _find_nth_occurrence(haystack: str, needle: str, occurrence: int) -> tuple[int, int] | None:
    """Find 1-indexed `occurrence` of `needle` in `haystack`."""
    if not needle or occurrence < 1:
        return None
    start = 0
    found = 0
    while True:
        idx = haystack.find(needle, start)
        if idx == -1:
            return None
        found += 1
        if found == occurrence:
            return (idx, idx + len(needle))
        start = idx + 1


def evaluate(spec: RuleSpec, text: str) -> tuple[EmittedCue, ...]:
    """Evaluate pronunciation rules against `text` and return sorted emitted cues."""
    norm_mode = spec.metadata.normalization
    norm = normalize_text(text, norm_mode)
    word_chars = spec.expanded_classes[spec.metadata.word_chars_class[1:]]

    # claimed[category] = set of normalized string indices already claimed or suppressed
    claimed: dict[str, set[int]] = {}
    emitted: list[EmittedCue] = []

    # Step A: Bounded word exceptions (longest normalized word first, then declaration order)
    ordered_exceptions = sorted(
        enumerate(spec.exceptions),
        key=lambda item: (-len(normalize_text(item[1].word, norm_mode)), item[0]),
    )
    for _, exc in ordered_exceptions:
        ignored = _ignored_char_set(spec, exc.ignore_classes)
        kept_indices, kept_chars = _filter_stream(norm, ignored)
        _, exc_word_chars = _filter_stream(normalize_text(exc.word, norm_mode), ignored)
        exc_word = "".join(exc_word_chars)
        wlen = len(exc_word)
        if wlen == 0 or wlen > len(kept_chars):
            continue

        exc_cmp = exc_word.lower() if exc.case_insensitive else exc_word
        stream_str = "".join(kept_chars)
        stream_cmp = stream_str.lower() if exc.case_insensitive else stream_str

        pos = 0
        n_kept = len(kept_chars)
        while pos <= n_kept - wlen:
            if stream_cmp[pos : pos + wlen] == exc_cmp:
                left_ok = pos == 0 or kept_chars[pos - 1] not in word_chars
                right_ok = exc.prefix_match or (
                    pos + wlen == n_kept or kept_chars[pos + wlen] not in word_chars
                )
                if left_ok and right_ok:
                    matched_slice = stream_cmp[pos : pos + wlen]
                    for ann in exc.annotations:
                        _, ann_chars = _filter_stream(
                            normalize_text(ann.substring, norm_mode), ignored
                        )
                        ann_str = "".join(ann_chars)
                        ann_cmp = ann_str.lower() if exc.case_insensitive else ann_str
                        rel_span = _find_nth_occurrence(matched_slice, ann_cmp, ann.occurrence)
                        if rel_span is None:
                            continue
                        rel_start, rel_end = rel_span
                        covered = set(kept_indices[pos + rel_start : pos + rel_end])
                        cat_claimed = claimed.setdefault(ann.category, set())
                        if covered & cat_claimed:
                            continue
                        cat_claimed.update(covered)
                        if ann.cue is not None:
                            span_start = kept_indices[pos + rel_start]
                            span_end = kept_indices[pos + rel_end - 1] + 1
                            emitted.append(
                                EmittedCue(
                                    start=span_start,
                                    end=span_end,
                                    substring=norm[span_start:span_end],
                                    cue_id=ann.cue,
                                    label=spec.cues[ann.cue].label,
                                    category=ann.category,
                                    rule_id=exc.id,
                                )
                            )
            pos += 1

    # Step B: Ordered contextual rules by (priority ASC, declaration order ASC)
    ordered_rules = sorted(
        enumerate(spec.rules),
        key=lambda item: (item[1].priority, item[0]),
    )
    stream_cache: dict[tuple[str, ...], tuple[list[int], list[str]]] = {}

    for _, rule in ordered_rules:
        if rule.ignore_classes not in stream_cache:
            ignored = _ignored_char_set(spec, rule.ignore_classes)
            stream_cache[rule.ignore_classes] = _filter_stream(norm, ignored)
        kept_indices, kept_chars = stream_cache[rule.ignore_classes]
        n_kept = len(kept_chars)
        cat_claimed = claimed.setdefault(rule.category, set())

        pos = 0
        while pos < n_kept:
            end_pos = _match_forward(
                kept_chars, pos, rule.match, spec.expanded_classes, word_chars
            )
            if end_pos is None or end_pos == pos:
                pos += 1
                continue

            if rule.left_context and not _match_backward(
                kept_chars, pos, rule.left_context, spec.expanded_classes, word_chars
            ):
                pos += 1
                continue
            if rule.right_context and (
                _match_forward(
                    kept_chars, end_pos, rule.right_context, spec.expanded_classes, word_chars
                )
                is None
            ):
                pos += 1
                continue
            if any(
                _match_backward(kept_chars, pos, seq, spec.expanded_classes, word_chars)
                for seq in rule.not_left
            ):
                pos += 1
                continue
            if any(
                _match_forward(kept_chars, end_pos, seq, spec.expanded_classes, word_chars)
                is not None
                for seq in rule.not_right
            ):
                pos += 1
                continue

            covered = set(kept_indices[pos:end_pos])
            if not (covered & cat_claimed):
                cat_claimed.update(covered)
                if rule.cue is not None:
                    span_start = kept_indices[pos]
                    span_end = kept_indices[end_pos - 1] + 1
                    emitted.append(
                        EmittedCue(
                            start=span_start,
                            end=span_end,
                            substring=norm[span_start:span_end],
                            cue_id=rule.cue,
                            label=spec.cues[rule.cue].label,
                            category=rule.category,
                            rule_id=rule.id,
                        )
                    )
            pos += 1

    emitted.sort(key=lambda c: (c.start, c.end, c.category, c.cue_id))
    return tuple(emitted)


def verify_test_case(spec: RuleSpec, case: TestCase) -> CaseResult:
    """Verify a single corpus test case against `spec`."""
    norm_mode = spec.metadata.normalization
    norm = normalize_text(case.text, norm_mode)
    emitted = evaluate(spec, case.text)
    errors: list[str] = []

    emitted_index = {(c.start, c.end, c.cue_id): c for c in emitted}
    expected_keys: set[tuple[int, int, str]] = set()

    for exp in case.expected_cues:
        target = normalize_text(exp.substring, norm_mode)
        span = _find_nth_occurrence(norm, target, exp.occurrence)
        if span is None:
            errors.append(
                f"expected substring {exp.substring!r} (occ {exp.occurrence}) not found in text"
            )
            continue
        key = (span[0], span[1], exp.cue_id)
        expected_keys.add(key)
        actual = emitted_index.get(key)
        if actual is None:
            errors.append(
                f"missing expected cue {exp.cue_id!r} on {exp.substring!r} "
                f"(occ {exp.occurrence}, span {span})"
            )
        elif actual.label != exp.expected_label:
            errors.append(
                f"label mismatch for {exp.cue_id!r} on {exp.substring!r}: "
                f"expected {exp.expected_label!r}, got {actual.label!r}"
            )

    for forb in case.forbidden_cues:
        target = normalize_text(forb.substring, norm_mode)
        span = _find_nth_occurrence(norm, target, forb.occurrence)
        if span is None:
            continue
        key = (span[0], span[1], forb.cue_id)
        if key in emitted_index:
            errors.append(
                f"forbidden cue {forb.cue_id!r} fired on {forb.substring!r} "
                f"(occ {forb.occurrence}, span {span})"
            )

    if case.exhaustive:
        extra = [
            c for c in emitted if (c.start, c.end, c.cue_id) not in expected_keys
        ]
        for c in extra:
            errors.append(
                f"unexpected cue in exhaustive mode: {c.cue_id!r} ({c.label!r}) "
                f"on {c.substring!r} at {(c.start, c.end)} via {c.rule_id}"
            )

    if case.normalization_check:
        nfc_cues = [
            (c.start, c.end, c.substring, c.cue_id, c.label)
            for c in evaluate(spec, unicodedata.normalize("NFC", case.text))
        ]
        nfd_cues = [
            (c.start, c.end, c.substring, c.cue_id, c.label)
            for c in evaluate(spec, unicodedata.normalize("NFD", case.text))
        ]
        if nfc_cues != nfd_cues:
            errors.append(
                f"NFC/NFD parity mismatch: NFC emitted {len(nfc_cues)} cues, "
                f"NFD emitted {len(nfd_cues)} cues"
            )

    return CaseResult(
        case_id=case.id,
        passed=len(errors) == 0,
        errors=tuple(errors),
        emitted=emitted,
    )


def verify_corpus(spec: RuleSpec, corpus: CorpusSpec) -> tuple[CaseResult, ...]:
    """Verify all passages and edge cases in `corpus`."""
    results: list[CaseResult] = []
    for case in (*corpus.passages, *corpus.edge_cases):
        results.append(verify_test_case(spec, case))
    return tuple(results)
