# Pronunciation Rule Specs & Test Corpora

Phase 1 establishes machine-readable YAML pronunciation specifications and verified biblical test corpora for **Lectio Greek**, **Lectio Hebrew**, and **Lectio Latin**, backed by a pure-Python schema validator and deterministic reference evaluator (`src/biblical_fonts/specs/`).

Every contextual rule in `specs/<lang>/rules.yaml` uses fixed-length token lists (no unbounded regular expressions) so Phase 2 OpenType Feature File (`.fea`) generation can compile them directly into `GSUB` Chaining Contextual Substitution lookups.

## Corpus & Spec Coverage

| Font Family | Spec Directory | Tradition | Normalization | Classes | Cues | Exceptions | Rules | Passages | Edge Cases |
| :--- | :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| **Lectio Greek** | `specs/greek/` | Erasmian | `NFC` | 28 | 22 | 0 | 25 | 3 | 14 |
| **Lectio Hebrew** | `specs/hebrew/` | Standard Academic | `HEBREW_CCC` | 14 | 16 | 30 | 61 | 3 | 15 |
| **Lectio Latin** | `specs/latin/` | Ecclesiastical | `NFC` | 23 | 15 | 3 | 21 | 3 | 23 |
| **Total** | `specs/` | — | — | **65** | **53** | **33** | **107** | **9** | **52** |

## Frozen Schema Summary (`schema_version: 1`)

All YAML files are parsed strictly with `yaml.safe_load` and validated by `biblical_fonts.specs.loader`.

### `rules.yaml`

- **`metadata`**: Declares `language`, OpenType `script` tag (`grek`, `hebr`, `latn`), `direction` (`ltr`/`rtl`), `tradition`, `base_font`, `normalization` (`NFC` or `HEBREW_CCC`), and `word_chars_class` (used to expand `#` word boundaries).
- **`classes`**: Named `UPPER_SNAKE_CASE` character and sequence sets supporting acyclic `@OTHER_CLASS` composition.
- **`cues`**: Visual/phonetic cue definitions (`label`, `ipa`, `category`, `color_role`, `placement_zone`, `description`). Conflict resolution is scoped per `category`, allowing orthogonal cues on the same cluster (for example, Greek `ᾧ` emits `rough_breathing`, `vowel_long_omega`, and `iota_subscript_silent`).
- **`exceptions`**: Bounded word-exception trie evaluated before contextual rules (longest match first; supports `prefix_match`, `case_insensitive`, `ignore_classes`, and `cue: null` suppression).
- **`rules`**: Ordered contextual rules evaluated by `(priority ASC, declaration order ASC)` using fixed-length `match`, `left_context`, `right_context`, `not_left`, `not_right`, and `ignore_classes` (which maps to OpenType `UseMarkFilteringSet` for ignoring Hebrew *te'amim*). Setting `cue: null` suppresses lower-priority rules in that category (compiles to FEA `ignore sub`).

### `corpus.yaml`

- **`passages`**: Canonical biblical and liturgical passages with subset `expected_cues` probes and `forbidden_cues` assertions (`exhaustive: false`).
- **`edge_cases`**: Minimal phonological and negative test cases (`exhaustive: true` by default) anchored by `(substring, occurrence)` rather than fragile codepoint offsets.
- **`normalization_check`**: When `true`, the evaluator runs against both `NFC(text)` and `NFD(text)` and asserts identical emitted cue sequences.

## Reference Evaluator Usage

```python
from pathlib import Path
from biblical_fonts.specs import evaluate, load_corpus, load_rules, verify_corpus

rules = load_rules(Path("specs/greek/rules.yaml"))
corpus = load_corpus(Path("specs/greek/corpus.yaml"), rules=rules)

for cue in evaluate(rules, "Ἐν ἀρχῇ ἦν ὁ λόγος"):
    print(f"{cue.substring!r} ({cue.start}:{cue.end}) -> {cue.cue_id} [{cue.label}]")

results = verify_corpus(rules, corpus)
assert all(r.passed for r in results)
```

## Verification Commands

```bash
make lint   # uv run ruff check .
make test   # uv run pytest
make check  # lint + test + zensical build --strict
```
