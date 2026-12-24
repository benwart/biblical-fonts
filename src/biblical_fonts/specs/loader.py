"""YAML loader and strict schema validator for rules.yaml and corpus.yaml."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml

from biblical_fonts.specs.schema import (
    SCHEMA_VERSION,
    VALID_COLOR_ROLES,
    VALID_DIRECTIONS,
    VALID_FEA_FEATURES,
    VALID_FEA_LOOKUP_TYPES,
    VALID_LANGUAGES,
    VALID_NORMALIZATIONS,
    VALID_PLACEMENT_ZONES,
    VALID_SCRIPTS,
    VALID_TIERS,
    VALID_TRADITIONS,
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

_CLASS_NAME_RE = re.compile(r"^[A-Z][A-Z0-9_]*$")
_SNAKE_ID_RE = re.compile(r"^[a-z][a-z0-9_]*$")


def _require_mapping(obj: Any, ctx: str) -> dict[str, Any]:
    if not isinstance(obj, dict):
        raise SpecValidationError(f"{ctx}: expected mapping, got {type(obj).__name__}")
    return obj


def _require_str(mapping: dict[str, Any], key: str, ctx: str, *, allow_empty: bool = False) -> str:
    if key not in mapping:
        raise SpecValidationError(f"{ctx}: missing required field '{key}'")
    val = mapping[key]
    if not isinstance(val, str):
        raise SpecValidationError(f"{ctx}.{key}: expected str, got {type(val).__name__}")
    if not allow_empty and not val:
        raise SpecValidationError(f"{ctx}.{key}: must be non-empty")
    return val


def _require_int(mapping: dict[str, Any], key: str, ctx: str) -> int:
    if key not in mapping:
        raise SpecValidationError(f"{ctx}: missing required field '{key}'")
    val = mapping[key]
    if isinstance(val, bool) or not isinstance(val, int):
        raise SpecValidationError(f"{ctx}.{key}: expected int, got {type(val).__name__}")
    return val


def _require_bool(mapping: dict[str, Any], key: str, ctx: str) -> bool:
    if key not in mapping:
        raise SpecValidationError(f"{ctx}: missing required field '{key}'")
    val = mapping[key]
    if not isinstance(val, bool):
        raise SpecValidationError(f"{ctx}.{key}: expected bool, got {type(val).__name__}")
    return val


def _require_list(mapping: dict[str, Any], key: str, ctx: str) -> list[Any]:
    if key not in mapping:
        raise SpecValidationError(f"{ctx}: missing required field '{key}'")
    val = mapping[key]
    if not isinstance(val, list):
        raise SpecValidationError(f"{ctx}.{key}: expected list, got {type(val).__name__}")
    return val


def _parse_token_list(
    raw: Any,
    ctx: str,
    classes: dict[str, tuple[str, ...]],
    *,
    allow_empty: bool = True,
    allow_boundary: bool = True,
) -> tuple[str, ...]:
    if not isinstance(raw, list):
        raise SpecValidationError(f"{ctx}: expected list of tokens, got {type(raw).__name__}")
    if not allow_empty and len(raw) == 0:
        raise SpecValidationError(f"{ctx}: must be non-empty")
    tokens: list[str] = []
    for idx, tok in enumerate(raw):
        if not isinstance(tok, str) or not tok:
            raise SpecValidationError(f"{ctx}[{idx}]: token must be a non-empty string")
        if tok == "#":
            if not allow_boundary:
                raise SpecValidationError(f"{ctx}[{idx}]: word boundary '#' not allowed here")
        elif tok.startswith("@"):
            cls_name = tok[1:]
            if cls_name not in classes:
                raise SpecValidationError(f"{ctx}[{idx}]: unknown class reference '{tok}'")
        tokens.append(tok)
    return tuple(tokens)


def _parse_class_ref_list(
    raw: Any, ctx: str, classes: dict[str, tuple[str, ...]]
) -> tuple[str, ...]:
    if not isinstance(raw, list):
        raise SpecValidationError(f"{ctx}: expected list of @CLASS refs, got {type(raw).__name__}")
    refs: list[str] = []
    for idx, tok in enumerate(raw):
        if not isinstance(tok, str) or not tok.startswith("@"):
            raise SpecValidationError(f"{ctx}[{idx}]: expected '@CLASS' reference, got {tok!r}")
        cls_name = tok[1:]
        if cls_name not in classes:
            raise SpecValidationError(f"{ctx}[{idx}]: unknown class reference '{tok}'")
        refs.append(tok)
    return tuple(refs)


def _expand_classes(classes: dict[str, tuple[str, ...]]) -> dict[str, frozenset[str]]:
    expanded: dict[str, frozenset[str]] = {}
    visiting: list[str] = []

    def resolve(name: str) -> frozenset[str]:
        if name in expanded:
            return expanded[name]
        if name in visiting:
            cycle = " -> ".join([*visiting, name])
            raise SpecValidationError(f"classes: cyclic @CLASS reference detected ({cycle})")
        visiting.append(name)
        items: set[str] = set()
        for entry in classes[name]:
            if entry.startswith("@"):
                ref = entry[1:]
                if ref not in classes:
                    raise SpecValidationError(
                        f"classes.{name}: unknown class reference '{entry}'"
                    )
                items.update(resolve(ref))
            else:
                items.add(entry)
        visiting.pop()
        result = frozenset(items)
        expanded[name] = result
        return result

    for cls_name in classes:
        resolve(cls_name)
    return expanded


def validate_rules_data(data: Any) -> RuleSpec:
    """Validate parsed YAML data against the frozen rules.yaml schema."""
    root = _require_mapping(data, "rules")
    version = _require_int(root, "schema_version", "rules")
    if version != SCHEMA_VERSION:
        raise SpecValidationError(
            f"rules.schema_version: expected {SCHEMA_VERSION}, got {version}"
        )

    # Classes (parsed before metadata so word_chars_class can be validated)
    raw_classes = _require_mapping(root.get("classes"), "rules.classes")
    classes: dict[str, tuple[str, ...]] = {}
    for cls_name, members in raw_classes.items():
        if not isinstance(cls_name, str) or not _CLASS_NAME_RE.match(cls_name):
            raise SpecValidationError(
                f"rules.classes: class name {cls_name!r} must be UPPER_SNAKE_CASE"
            )
        if not isinstance(members, list) or len(members) == 0:
            raise SpecValidationError(f"rules.classes.{cls_name}: must be a non-empty list")
        parsed_members: list[str] = []
        for idx, member in enumerate(members):
            if not isinstance(member, str) or not member:
                raise SpecValidationError(
                    f"rules.classes.{cls_name}[{idx}]: expected non-empty string"
                )
            parsed_members.append(member)
        classes[cls_name] = tuple(parsed_members)
    expanded_classes = _expand_classes(classes)

    # Metadata
    raw_meta = _require_mapping(root.get("metadata"), "rules.metadata")
    language = _require_str(raw_meta, "language", "rules.metadata")
    if language not in VALID_LANGUAGES:
        raise SpecValidationError(f"rules.metadata.language: invalid value {language!r}")
    script = _require_str(raw_meta, "script", "rules.metadata")
    if script not in VALID_SCRIPTS:
        raise SpecValidationError(f"rules.metadata.script: invalid value {script!r}")
    direction = _require_str(raw_meta, "direction", "rules.metadata")
    if direction not in VALID_DIRECTIONS:
        raise SpecValidationError(f"rules.metadata.direction: invalid value {direction!r}")
    tradition = _require_str(raw_meta, "tradition", "rules.metadata")
    if tradition not in VALID_TRADITIONS:
        raise SpecValidationError(f"rules.metadata.tradition: invalid value {tradition!r}")
    base_font = _require_str(raw_meta, "base_font", "rules.metadata")
    normalization = _require_str(raw_meta, "normalization", "rules.metadata")
    if normalization not in VALID_NORMALIZATIONS:
        raise SpecValidationError(
            f"rules.metadata.normalization: invalid value {normalization!r}"
        )
    word_chars_class = _require_str(raw_meta, "word_chars_class", "rules.metadata")
    if not word_chars_class.startswith("@") or word_chars_class[1:] not in classes:
        raise SpecValidationError(
            f"rules.metadata.word_chars_class: unknown class reference {word_chars_class!r}"
        )
    metadata = RuleMetadata(
        language=language,
        script=script,
        direction=direction,
        tradition=tradition,
        base_font=base_font,
        normalization=normalization,
        word_chars_class=word_chars_class,
    )

    # Cues
    raw_cues = _require_mapping(root.get("cues"), "rules.cues")
    cues: dict[str, CueDef] = {}
    for cue_id, raw_cue in raw_cues.items():
        if not isinstance(cue_id, str) or not _SNAKE_ID_RE.match(cue_id):
            raise SpecValidationError(f"rules.cues: cue_id {cue_id!r} must be snake_case")
        cue_map = _require_mapping(raw_cue, f"rules.cues.{cue_id}")
        label = _require_str(cue_map, "label", f"rules.cues.{cue_id}")
        ipa = _require_str(cue_map, "ipa", f"rules.cues.{cue_id}", allow_empty=True)
        category = _require_str(cue_map, "category", f"rules.cues.{cue_id}")
        color_role = _require_str(cue_map, "color_role", f"rules.cues.{cue_id}")
        if color_role not in VALID_COLOR_ROLES:
            raise SpecValidationError(
                f"rules.cues.{cue_id}.color_role: invalid value {color_role!r}"
            )
        placement_zone = _require_str(cue_map, "placement_zone", f"rules.cues.{cue_id}")
        if placement_zone not in VALID_PLACEMENT_ZONES:
            raise SpecValidationError(
                f"rules.cues.{cue_id}.placement_zone: invalid value {placement_zone!r}"
            )
        description = cue_map.get("description", "")
        if not isinstance(description, str):
            raise SpecValidationError(f"rules.cues.{cue_id}.description: expected str")
        cues[cue_id] = CueDef(
            id=cue_id,
            label=label,
            ipa=ipa,
            category=category,
            color_role=color_role,
            placement_zone=placement_zone,
            description=description,
        )

    # Exceptions
    raw_exceptions = _require_list(root, "exceptions", "rules")
    exceptions: list[ExceptionRule] = []
    seen_exc_ids: set[str] = set()
    default_ci = language in {"latin", "greek"}
    for idx, raw_exc in enumerate(raw_exceptions):
        ctx = f"rules.exceptions[{idx}]"
        exc_map = _require_mapping(raw_exc, ctx)
        exc_id = _require_str(exc_map, "id", ctx)
        if not _SNAKE_ID_RE.match(exc_id):
            raise SpecValidationError(f"{ctx}.id: {exc_id!r} must be snake_case")
        if exc_id in seen_exc_ids:
            raise SpecValidationError(f"{ctx}.id: duplicate exception id {exc_id!r}")
        seen_exc_ids.add(exc_id)
        word = _require_str(exc_map, "word", ctx)
        prefix_match = exc_map.get("prefix_match", False)
        if not isinstance(prefix_match, bool):
            raise SpecValidationError(f"{ctx}.prefix_match: expected bool")
        case_insensitive = exc_map.get("case_insensitive", default_ci)
        if not isinstance(case_insensitive, bool):
            raise SpecValidationError(f"{ctx}.case_insensitive: expected bool")
        ignore_classes = (
            _parse_class_ref_list(exc_map["ignore_classes"], f"{ctx}.ignore_classes", classes)
            if "ignore_classes" in exc_map
            else ()
        )
        raw_anns = _require_list(exc_map, "annotations", ctx)
        if len(raw_anns) == 0:
            raise SpecValidationError(f"{ctx}.annotations: must be non-empty")
        annotations: list[ExceptionAnnotation] = []
        for ann_idx, raw_ann in enumerate(raw_anns):
            ann_ctx = f"{ctx}.annotations[{ann_idx}]"
            ann_map = _require_mapping(raw_ann, ann_ctx)
            substring = _require_str(ann_map, "substring", ann_ctx)
            category = _require_str(ann_map, "category", ann_ctx)
            occurrence = ann_map.get("occurrence", 1)
            if isinstance(occurrence, bool) or not isinstance(occurrence, int) or occurrence < 1:
                raise SpecValidationError(f"{ann_ctx}.occurrence: expected int >= 1")
            if "cue" not in ann_map:
                raise SpecValidationError(f"{ann_ctx}: missing required field 'cue'")
            cue_val = ann_map["cue"]
            if cue_val is not None:
                if not isinstance(cue_val, str) or cue_val not in cues:
                    raise SpecValidationError(f"{ann_ctx}.cue: unknown cue {cue_val!r}")
                if cues[cue_val].category != category:
                    raise SpecValidationError(
                        f"{ann_ctx}.category: {category!r} does not match "
                        f"cues[{cue_val!r}].category ({cues[cue_val].category!r})"
                    )
            annotations.append(
                ExceptionAnnotation(
                    substring=substring,
                    category=category,
                    cue=cue_val,
                    occurrence=occurrence,
                )
            )
        notes = exc_map.get("notes", "")
        if not isinstance(notes, str):
            raise SpecValidationError(f"{ctx}.notes: expected str")
        exceptions.append(
            ExceptionRule(
                id=exc_id,
                word=word,
                annotations=tuple(annotations),
                prefix_match=prefix_match,
                case_insensitive=case_insensitive,
                ignore_classes=ignore_classes,
                notes=notes,
            )
        )

    # Contextual rules
    raw_rules = _require_list(root, "rules", "rules")
    rules: list[ContextualRule] = []
    seen_rule_ids: set[str] = set()
    for idx, raw_rule in enumerate(raw_rules):
        ctx = f"rules.rules[{idx}]"
        rule_map = _require_mapping(raw_rule, ctx)
        rule_id = _require_str(rule_map, "id", ctx)
        if not _SNAKE_ID_RE.match(rule_id):
            raise SpecValidationError(f"{ctx}.id: {rule_id!r} must be snake_case")
        if rule_id in seen_rule_ids:
            raise SpecValidationError(f"{ctx}.id: duplicate rule id {rule_id!r}")
        seen_rule_ids.add(rule_id)
        tier = _require_int(rule_map, "tier", ctx)
        if tier not in VALID_TIERS:
            raise SpecValidationError(f"{ctx}.tier: expected 1, 2, or 3, got {tier}")
        priority = _require_int(rule_map, "priority", ctx)
        if priority < 1:
            raise SpecValidationError(f"{ctx}.priority: expected positive int, got {priority}")
        category = _require_str(rule_map, "category", ctx)
        match = _parse_token_list(
            rule_map.get("match"),
            f"{ctx}.match",
            classes,
            allow_empty=False,
            allow_boundary=False,
        )
        left_context = (
            _parse_token_list(rule_map["left_context"], f"{ctx}.left_context", classes)
            if "left_context" in rule_map
            else ()
        )
        right_context = (
            _parse_token_list(rule_map["right_context"], f"{ctx}.right_context", classes)
            if "right_context" in rule_map
            else ()
        )
        not_left_list: list[tuple[str, ...]] = []
        if "not_left" in rule_map:
            raw_nl = _require_list(rule_map, "not_left", ctx)
            for nl_idx, seq in enumerate(raw_nl):
                not_left_list.append(
                    _parse_token_list(seq, f"{ctx}.not_left[{nl_idx}]", classes, allow_empty=False)
                )
        not_right_list: list[tuple[str, ...]] = []
        if "not_right" in rule_map:
            raw_nr = _require_list(rule_map, "not_right", ctx)
            for nr_idx, seq in enumerate(raw_nr):
                not_right_list.append(
                    _parse_token_list(
                        seq, f"{ctx}.not_right[{nr_idx}]", classes, allow_empty=False
                    )
                )
        ignore_classes = (
            _parse_class_ref_list(rule_map["ignore_classes"], f"{ctx}.ignore_classes", classes)
            if "ignore_classes" in rule_map
            else ()
        )
        if "cue" not in rule_map:
            raise SpecValidationError(f"{ctx}: missing required field 'cue'")
        cue_val = rule_map["cue"]
        if cue_val is not None:
            if not isinstance(cue_val, str) or cue_val not in cues:
                raise SpecValidationError(f"{ctx}.cue: unknown cue {cue_val!r}")
            if cues[cue_val].category != category:
                raise SpecValidationError(
                    f"{ctx}.category: {category!r} does not match "
                    f"cues[{cue_val!r}].category ({cues[cue_val].category!r})"
                )

        raw_fea = _require_mapping(rule_map.get("fea_mapping"), f"{ctx}.fea_mapping")
        fea_feature = _require_str(raw_fea, "feature", f"{ctx}.fea_mapping")
        if fea_feature not in VALID_FEA_FEATURES:
            raise SpecValidationError(
                f"{ctx}.fea_mapping.feature: invalid value {fea_feature!r}"
            )
        fea_lookup_type = _require_str(raw_fea, "lookup_type", f"{ctx}.fea_mapping")
        if fea_lookup_type not in VALID_FEA_LOOKUP_TYPES:
            raise SpecValidationError(
                f"{ctx}.fea_mapping.lookup_type: invalid value {fea_lookup_type!r}"
            )
        fea_lookup_group = _require_str(raw_fea, "lookup_group", f"{ctx}.fea_mapping")
        fea_mapping = FeaMapping(
            feature=fea_feature,
            lookup_type=fea_lookup_type,
            lookup_group=fea_lookup_group,
        )
        notes = rule_map.get("notes", "")
        if not isinstance(notes, str):
            raise SpecValidationError(f"{ctx}.notes: expected str")

        rules.append(
            ContextualRule(
                id=rule_id,
                tier=tier,
                priority=priority,
                category=category,
                match=match,
                cue=cue_val,
                fea_mapping=fea_mapping,
                left_context=left_context,
                right_context=right_context,
                not_left=tuple(not_left_list),
                not_right=tuple(not_right_list),
                ignore_classes=ignore_classes,
                notes=notes,
            )
        )

    return RuleSpec(
        schema_version=version,
        metadata=metadata,
        classes=classes,
        expanded_classes=expanded_classes,
        cues=cues,
        exceptions=tuple(exceptions),
        rules=tuple(rules),
    )


def validate_corpus_data(data: Any, rules: RuleSpec | None = None) -> CorpusSpec:
    """Validate parsed YAML data against the frozen corpus.yaml schema."""
    root = _require_mapping(data, "corpus")
    version = _require_int(root, "schema_version", "corpus")
    if version != SCHEMA_VERSION:
        raise SpecValidationError(
            f"corpus.schema_version: expected {SCHEMA_VERSION}, got {version}"
        )

    raw_meta = _require_mapping(root.get("metadata"), "corpus.metadata")
    language = _require_str(raw_meta, "language", "corpus.metadata")
    if language not in VALID_LANGUAGES:
        raise SpecValidationError(f"corpus.metadata.language: invalid value {language!r}")
    tradition = _require_str(raw_meta, "tradition", "corpus.metadata")
    if tradition not in VALID_TRADITIONS:
        raise SpecValidationError(f"corpus.metadata.tradition: invalid value {tradition!r}")
    rules_ref = _require_str(raw_meta, "rules_ref", "corpus.metadata")
    metadata = CorpusMetadata(language=language, tradition=tradition, rules_ref=rules_ref)

    if rules is not None:
        if metadata.language != rules.metadata.language:
            raise SpecValidationError(
                f"corpus.metadata.language ({metadata.language!r}) != "
                f"rules.metadata.language ({rules.metadata.language!r})"
            )
        if metadata.tradition != rules.metadata.tradition:
            raise SpecValidationError(
                f"corpus.metadata.tradition ({metadata.tradition!r}) != "
                f"rules.metadata.tradition ({rules.metadata.tradition!r})"
            )

    seen_ids: set[str] = set()

    def parse_cases(
        raw_list: list[Any], section: str, *, require_source: bool, default_exhaustive: bool
    ) -> tuple[TestCase, ...]:
        cases: list[TestCase] = []
        for idx, raw_case in enumerate(raw_list):
            ctx = f"corpus.{section}[{idx}]"
            case_map = _require_mapping(raw_case, ctx)
            case_id = _require_str(case_map, "id", ctx)
            if not _SNAKE_ID_RE.match(case_id):
                raise SpecValidationError(f"{ctx}.id: {case_id!r} must be snake_case")
            if case_id in seen_ids:
                raise SpecValidationError(f"{ctx}.id: duplicate test case id {case_id!r}")
            seen_ids.add(case_id)

            source: str | None = None
            if require_source:
                source = _require_str(case_map, "source", ctx)
            elif "source" in case_map and case_map["source"] is not None:
                source = _require_str(case_map, "source", ctx)

            description = _require_str(case_map, "description", ctx)
            text = _require_str(case_map, "text", ctx)
            normalization_check = _require_bool(case_map, "normalization_check", ctx)
            exhaustive = case_map.get("exhaustive", default_exhaustive)
            if not isinstance(exhaustive, bool):
                raise SpecValidationError(f"{ctx}.exhaustive: expected bool")

            raw_expected = _require_list(case_map, "expected_cues", ctx)
            expected: list[ExpectedCue] = []
            for e_idx, raw_e in enumerate(raw_expected):
                e_ctx = f"{ctx}.expected_cues[{e_idx}]"
                e_map = _require_mapping(raw_e, e_ctx)
                substring = _require_str(e_map, "substring", e_ctx)
                cue_id = _require_str(e_map, "cue_id", e_ctx)
                expected_label = _require_str(e_map, "expected_label", e_ctx)
                occurrence = e_map.get("occurrence", 1)
                if (
                    isinstance(occurrence, bool)
                    or not isinstance(occurrence, int)
                    or occurrence < 1
                ):
                    raise SpecValidationError(f"{e_ctx}.occurrence: expected int >= 1")
                if rules is not None:
                    if cue_id not in rules.cues:
                        raise SpecValidationError(f"{e_ctx}.cue_id: unknown cue {cue_id!r}")
                    if rules.cues[cue_id].label != expected_label:
                        raise SpecValidationError(
                            f"{e_ctx}.expected_label: {expected_label!r} != "
                            f"rules.cues[{cue_id!r}].label ({rules.cues[cue_id].label!r})"
                        )
                expected.append(
                    ExpectedCue(
                        substring=substring,
                        cue_id=cue_id,
                        expected_label=expected_label,
                        occurrence=occurrence,
                    )
                )

            raw_forbidden = case_map.get("forbidden_cues", [])
            if not isinstance(raw_forbidden, list):
                raise SpecValidationError(f"{ctx}.forbidden_cues: expected list")
            forbidden: list[ForbiddenCue] = []
            for f_idx, raw_f in enumerate(raw_forbidden):
                f_ctx = f"{ctx}.forbidden_cues[{f_idx}]"
                f_map = _require_mapping(raw_f, f_ctx)
                substring = _require_str(f_map, "substring", f_ctx)
                cue_id = _require_str(f_map, "cue_id", f_ctx)
                occurrence = f_map.get("occurrence", 1)
                if (
                    isinstance(occurrence, bool)
                    or not isinstance(occurrence, int)
                    or occurrence < 1
                ):
                    raise SpecValidationError(f"{f_ctx}.occurrence: expected int >= 1")
                if rules is not None and cue_id not in rules.cues:
                    raise SpecValidationError(f"{f_ctx}.cue_id: unknown cue {cue_id!r}")
                forbidden.append(
                    ForbiddenCue(substring=substring, cue_id=cue_id, occurrence=occurrence)
                )

            cases.append(
                TestCase(
                    id=case_id,
                    description=description,
                    text=text,
                    normalization_check=normalization_check,
                    expected_cues=tuple(expected),
                    forbidden_cues=tuple(forbidden),
                    exhaustive=exhaustive,
                    source=source,
                )
            )
        return tuple(cases)

    passages = parse_cases(
        _require_list(root, "passages", "corpus"),
        "passages",
        require_source=True,
        default_exhaustive=False,
    )
    edge_cases = parse_cases(
        _require_list(root, "edge_cases", "corpus"),
        "edge_cases",
        require_source=False,
        default_exhaustive=True,
    )

    return CorpusSpec(
        schema_version=version,
        metadata=metadata,
        passages=passages,
        edge_cases=edge_cases,
    )


def load_rules(path: str | Path) -> RuleSpec:
    """Load and validate a rules.yaml file using yaml.safe_load."""
    file_path = Path(path)
    with file_path.open("r", encoding="utf-8") as fh:
        data = yaml.safe_load(fh)
    return validate_rules_data(data)


def load_corpus(path: str | Path, rules: RuleSpec | None = None) -> CorpusSpec:
    """Load and validate a corpus.yaml file using yaml.safe_load."""
    file_path = Path(path)
    with file_path.open("r", encoding="utf-8") as fh:
        data = yaml.safe_load(fh)
    return validate_corpus_data(data, rules=rules)
