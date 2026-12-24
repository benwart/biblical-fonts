# Biblical Language Fonts

Separate OpenType fonts for **Biblical Greek (Koine)**, **Biblical Hebrew**, and **Biblical / Ecclesiastical Latin** that render the original language text while visually displaying pronunciation cues as you read or type.

## Vision

Learning to read the Bible in its original languages requires simultaneously recognizing unfamiliar scripts, contextual spelling rules, vowel systems, and pronunciation shifts. Traditional study tools separate the text from pronunciation via interlinear glosses or side-by-side transliterations, which pull the reader's eye away from the original script.

This project takes a different approach: **put the pronunciation hints directly inside the font itself**. When you type or open standard Unicode biblical text in any application or browser that supports OpenType color fonts, the font renders the authentic script alongside subtle, consistent visual cues showing how each letter, digraph, or mark sounds.

- **Authentic Unicode text**: No custom encoding or altered text—copying and pasting preserves the exact original Unicode characters.
- **Zero runtime dependencies**: Everything runs locally in the font's OpenType shaping and color tables, with no plugins, JavaScript libraries, or network calls.
- **Separate, script-focused fonts**: Each language ships as its own dedicated font family so shaping rules, metrics, and reading direction (LTR vs. RTL) stay clean and independent.

## Inspiration: Say Sans

This project is directly inspired by **[Say Sans](https://adam.am/saysans/)**, created by Adam Miribyan and released under the SIL Open Font License.

Say Sans demonstrates that a single OpenType color font (`COLR`/`CPAL`, distributed as `.ttf` and `.woff2`) can embed pronunciation intelligence directly into typography for American English:

- **Contextual pronunciation hints** rendered as compact, color-coded marks attached to letters when their sound is non-obvious.
- **Silent letter styling** and **stress cues** applied directly through OpenType substitution rules.
- **Stable horizontal metrics** so toggling or dialing down the help level never causes letters or line breaks to reflow.
- **Local-only execution**—one font file, nothing to sign up for, and nothing typed ever leaves the user's device.

Where Say Sans tackles English orthography, this repository applies the same font-native philosophy to the three classical languages of biblical study.

## The Three Fonts

| Font | Script | Direction | Primary Pronunciation Target | Key Visual Cues |
| :--- | :--- | :--- | :--- | :--- |
| [Biblical Greek (Koine)](fonts/greek.md) | Greek (Polytonic) | LTR | Erasmian (with Reconstructed Koine planned) | Diphthongs, rough/smooth breathings, gamma-nasals, vowel length, stress |
| [Biblical Hebrew](fonts/hebrew.md) | Hebrew (Pointed) | RTL | Standard Academic / Israeli-aligned (with Tiberian cues) | Vocal vs. silent sheva, qamats gadol vs. qatan, begadkefat dagesh, quiescent letters |
| [Biblical / Ecclesiastical Latin](fonts/latin.md) | Latin | LTR | Ecclesiastical (Italianate / Liturgical) | Palatalized `c`/`g`, digraphs (`ae`, `oe`, `gn`, `sc`, `ti`), silent `h`, syllable stress |

## How It Works

```mermaid
flowchart LR
    U["Standard Unicode Text"] --> S["OpenType GSUB / GPOS Shaping"]
    S --> C["COLR / CPAL Color Layers"]
    C --> R["Rendered Original Script + Pronunciation Cues"]
```

For technical details on the font compilation pipeline, OpenType tables, and project milestones, see [Architecture & Roadmap](architecture.md). For Phase 1 machine-readable pronunciation rules and test corpora, see [Pronunciation Rule Specs](specs.md). For base-font candidate evaluations, see [Font Selection & Architecture Spikes](spikes/index.md), and for the **Lectio** brand marks and palette, see [Logo & Brand](logo.md).
