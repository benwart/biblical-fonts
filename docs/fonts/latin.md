# Biblical / Ecclesiastical Latin

A dedicated font for **Biblical and Ecclesiastical Latin** (the Latin Vulgate and liturgical texts) that renders standard Latin script while displaying contextual pronunciation cues as you read or type.

!!! success "Approved Starter Base Font"
    - **Base Font**: **Source Serif 4** (Adobe)
    - **License**: `SIL OFL 1.1` (`LICENSE-OFL.txt`; bundle upstream copyright and `OFL.txt` with releases)
    - **RFN Constraint**: Reserved Font Name `"Source"` — derived font must use an original family name.
    - **Source Format**: Native UFO + modular `.fea` (compiled via `fontmake`/`ufo2ft` + `fontTools`)
    - **Spike Reference**: See [Latin Font Selection Spike](../spikes/latin.md) for the candidate comparison, Vulgate/liturgical test passages, and open questions.

## Unicode & Script Scope

- **Basic Latin** (`U+0020–U+007E`): Full uppercase and lowercase Latin alphabet and standard punctuation.
- **Latin-1 Supplement** (`U+0080–U+00FF`): Ligatures (`æ`, `œ`), acute stress accents (`á`, `é`, `í`, `ó`, `ú`) commonly printed in liturgical and Vulgate study editions, and diaereses (`ë`, `ï`) used to break diphthongs.
- **Latin Extended-A** (`U+0100–U+017F`): Optional vowel macrons (`ā`, `ē`, `ī`, `ō`, `ū`) when present in pedagogical texts.

## Pronunciation System Choices

| System | Description | Planned Role |
| :--- | :--- | :--- |
| **Ecclesiastical (Italianate / Liturgical)** | Traditional church pronunciation used for reading the Latin Vulgate and liturgical texts; soft palatalized `c`/`g` before front vowels, `ae`/`oe` merged to `/e/`, and `ti` + vowel as `/tsi/`. | **Primary default** for this font. |
| **Restored Classical** | Reconstructed 1st-century BCE Roman pronunciation (hard `c`/`g` everywhere, `v` as `/w/`, distinct `ae`/`oe` diphthongs). | Planned alternate via OpenType stylistic set (`ss01`). |

## Visual Rendering & Display Goals

Because Latin uses the same alphabet as English, English-speaking readers often carry over English vowel and consonant habits. The font's visual cues highlight where Ecclesiastical Latin diverges from English:

1. **Palatalized Consonants (`c`, `g`, `sc`)**:
   - `c` before `e`, `i`, `æ`, `œ`, `y` pronounced `/tʃ/` ("ch", as in *caelum*, *ecce*).
   - `g` before `e`, `i`, `æ`, `œ`, `y` pronounced `/dʒ/` ("j", as in *genus*, *regina*).
   - `sc` before front vowels pronounced `/ʃ/` ("sh", as in *descendit*).
2. **Contextual Digraphs**:
   - `ae` / `æ` and `oe` / `œ` pronounced as a single pure `/e/` sound (unless separated by diaeresis, e.g., *Israël*).
   - `gn` pronounced `/ɲ/` ("ny", as in *Agnus*).
   - `ti` followed by a vowel (when not preceded by `s`, `t`, `x`) pronounced `/tsi/` (as in *gratia*, *oratio*).
   - `ch`, `ph`, `th` cues (`ch` as `/k/`, `ph` as `/f/`, `th` as `/t/`).
3. **Silent Letters**: Subtle muted treatment for silent `h` (with contextual handling for *mihi* / *nihil* where ecclesiastical tradition often pronounces `h` as `/k/`).
4. **Pure Vowels & Stress**: Consistent five-vowel quality cues (`a`, `e`, `i`, `o`, `u`) preventing English diphthongization, plus visual emphasis on acute-marked stressed syllables when present in liturgical texts.
5. **Unchanged Character Spacing**: Like Say Sans, hints appear cleanly above or on the glyph layer without altering advance widths or breaking word layout.
