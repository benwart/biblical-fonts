# Biblical Greek (Koine)

A dedicated font for **Koine Greek** (the Greek of the New Testament and the Septuagint) that renders standard polytonic Unicode Greek while visually surfacing pronunciation cues for learners and readers.

!!! success "Approved Starter Base Font"
    - **Base Font**: **Gentium v7** (SIL Global)
    - **License**: `SIL OFL 1.1` (`LICENSE-OFL.txt`; bundle upstream copyright and `OFL.txt` with releases)
    - **RFN Constraint**: Reserved Font Names `"Gentium"` and `"SIL"` — derived font must use an original family name.
    - **Source Format**: Native UFO3 + `.designspace` + `.feax` (compiled via `fontmake`/`ufo2ft` + `fontTools`)
    - **Spike Reference**: See [Greek Font Selection Spike](../spikes/greek.md) for the candidate comparison, canonical polytonic test passages, and open questions.

## Unicode & Script Scope

The font targets standard normalized polytonic Greek text:

- **Greek and Coptic** (`U+0370–U+03FF`): Base uppercase and lowercase letters, final sigma (`ς`), and standard punctuation.
- **Greek Extended** (`U+1F00–U+1FFF`): Precomposed vowels with breathing marks (smooth `᾿` / rough `῾`), accents (acute, grave, circumflex), and iota subscript (`ͅ`).
- **Combining Diacritical Marks** (`U+0300–U+036F`): Decomposed (NFD) polytonic sequences, normalized consistently during shaping so both NFC and NFD texts render identically.

## Pronunciation System Choices

Biblical Greek is taught using several pronunciation conventions. Rather than forcing an undocumented hybrid, this project defines a clear primary target and plans for alternative conventions via OpenType stylistic sets:

| System | Description | Planned Role |
| :--- | :--- | :--- |
| **Erasmian** | Traditional academic system assigning distinct sounds to each vowel and diphthong; widely used in North American seminaries and introductory grammars. | **Primary default** (maximizes one-to-one visual distinction between spelled vowels). |
| **Reconstructed Koine (e.g., Buth)** | Historically reconstructed 1st-century phonology reflecting mergers in progress during the Roman era (fricative voiced stops, raised diphthongs). | Planned alternate via OpenType stylistic set (`ss01`). |
| **Modern Greek** | Contemporary Greek pronunciation with full iotacism and fricative stops. | Out of scope for initial milestones; possible future stylistic set. |

## Visual Rendering & Display Goals

The visual cues focus on the contextual patterns that slow down readers of Koine Greek:

1. **Diphthongs**: Contextual cues spanning two-vowel pairs (`αι`, `ει`, `οι`, `υι`, `αυ`, `ευ`, `ηυ`, `ου`) so they read as a single sound unit rather than two separate vowels, while respecting diaeresis (`¨`) when vowels are pronounced separately.
2. **Breathing Marks**: Clear visual emphasis on **rough breathing** (`῾` = `/h/` onset, including initial `ῥ`) versus unobtrusive **smooth breathing** (`᾿` = silent).
3. **Gamma-Nasals**: Contextual substitution highlighting `γ` as `/ŋ/` ("ng") before velars (`γγ`, `γκ`, `γξ`, `γχ`).
4. **Silent / Subtle Marks**: Visual distinction for **iota subscript** (`ᾳ`, `ῃ`, `ῳ`), which is traditionally silent in pronunciation while remaining grammatically significant.
5. **Vowel Quality & Length**: Subtle differentiation between short (`ε`, `ο`) and long (`η`, `ω`) vowels, and accent-driven syllable stress cues.
6. **Stable Metrics**: Pronunciation hints sit in dedicated vertical clearance (similar to Say Sans) so Greek letterforms remain crisp, familiar, and horizontally stable.
