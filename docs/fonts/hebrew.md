# Biblical Hebrew

A dedicated right-to-left (RTL) font for **pointed Biblical Hebrew** (the Masoretic Text of the Hebrew Bible / Tanakh) that renders standard Unicode Hebrew with niqqud while visually clarifying context-dependent pronunciation rules.

!!! success "Approved Starter Base Font"
    - **Base Font**: **Noto Serif Hebrew** (`notofonts/hebrew`)
    - **License**: `SIL OFL 1.1` (`LICENSE-OFL.txt`; bundle upstream copyright and `OFL.txt` with releases)
    - **RFN Constraint**: None (no Reserved Font Name declared upstream).
    - **Source Format**: `.glyphs` (compiled via `fontmake`/`ufo2ft` + `fontTools`)
    - **Spike Reference**: See [Hebrew Font Selection Spike](../spikes/hebrew.md) for the candidate comparison, Masoretic test passages, pure-`GSUB` *sheva*/*qamats qatan* analysis, and open questions.

## Unicode & Script Scope

The font targets pointed Masoretic Hebrew encoded in standard Unicode:

- **Hebrew Block** (`U+0590–U+05FF`):
  - All 22 consonants plus the 5 final (*sofit*) forms (`ך`, `ם`, `ן`, `ף`, `ץ`).
  - *Niqqud* vowel points (patah, qamats, segol, tsere, hiriq, holam, qubuts, shureq, sheva, and hatef compound vowels).
  - Consonant modifiers: *dagesh* / *mappiq* (`ּ`), *shin* dot (`ׁ`), *sin* dot (`ׂ`), and *rafe* (`ֿ`).
  - Punctuation and connectors: *maqaf* (`־`), *sof pasuq* (`׃`), and *meteg* / *silluq* (`ֽ`).
- **Cantillation Marks (*Te'amim*)**: Preserved and positioned cleanly without colliding with pronunciation hints, even when cantillation marks are present in the source text.

## Pronunciation System Choices

| System | Description | Planned Role |
| :--- | :--- | :--- |
| **Standard Academic (Israeli-aligned)** | Widely taught in modern seminaries and university Biblical Hebrew courses; clear five-vowel system with standard *begadkefat* distinctions (`ב`, `כ`, `פ`) and consistent stress marking. | **Primary default** for initial release. |
| **Reconstructed Tiberian** | Distinguishes all six *begadkefat* stops/fricatives, guttural articulation, and historical vowel length distinctions. | Planned alternate via OpenType stylistic set (`ss01`). |

## Visual Rendering & Display Goals

Hebrew reading difficulty rarely comes from isolated consonant shapes—it comes from **contextual rules** where the same mark represents two different sounds. The font targets these exact ambiguities:

1. **Vocal vs. Silent *Sheva* (`ְ`)**: Visually distinguish *sheva na* (pronounced) from *sheva nach* (silent syllable closer) based on syllable context, initial position, doubled letters, and preceding short/long vowels.
2. ***Qamats Gadol* vs. *Qamats Qatan* (`ָ`)**: Visually separate the `/a/` (*qamats gadol*) from the `/o/` (*qamats qatan*) in closed, unstressed syllables (e.g., `כָּל־`, `חָכְמָה`).
3. ***Begadkefat* & *Dagesh* Cues**: Distinguish soft vs. hard pronunciation on `ב`/`בּ`, `כ`/`כּ`, `פ`/`פּ` (and optionally `ג`, `ד`, `ת`), and signal *dagesh chazak* (gemination) vs. *dagesh kal*.
4. **Silent & Quiescent Letters**: Subtle muted styling for *matres lectionis* (vowel letters like quiescent `א`, final `ה`, or `ו`/`י` acting purely as vowels) so readers immediately see which letters carry consonantal sound.
5. ***Shin* (`שׁ`) vs. *Sin* (`שׂ`) & Furtive *Patah***: High-clarity cues for *shin* (`/sh/`) vs. *sin* (`/s/`) and for furtive *patah* before final gutturals (`ח`, `ע`, `הּ`), which is pronounced *before* the consonant.
6. **Strict RTL Shaping Integrity**: All GSUB/GPOS rules and `COLR` layers are authored and tested for right-to-left HarfBuzz and CoreText shaping without reversing mark attachment order.
