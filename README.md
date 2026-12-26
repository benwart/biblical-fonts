# biblical-fonts

Bible Language Fonts with Visual Display of Pronunciation.

Documentation: [benwart.github.io/biblical-fonts](https://benwart.github.io/biblical-fonts/) · [Web Usage](docs/usage.md) · [Rule Specs](docs/specs.md) · [Lectio Logo & Brand](docs/logo.md)

## Approved Starter Base Fonts

Additional base fonts may be added later; initial builds derive from these approved upstream families:

- **Biblical Greek (Koine)**: **Gentium v7** (SIL Global, SIL OFL 1.1; RFNs `"Gentium"`, `"SIL"`)
- **Biblical Hebrew**: **Noto Serif Hebrew** (`notofonts/hebrew`, SIL OFL 1.1; no RFN)
- **Biblical / Ecclesiastical Latin**: **Source Serif 4** (Adobe, SIL OFL 1.1; RFN `"Source"`)

## Licensing

This repository uses a dual-license strategy separating code/documentation from font software:

| Scope / Paths | License | License File |
| :--- | :--- | :--- |
| Code, build scripts, FEA generators, tests, and documentation (`docs/`, tooling, config) | **MIT License** | [`LICENSE`](LICENSE) |
| Font sources and compiled `.ttf` / `.woff2` binaries (`fonts/`) | **SIL Open Font License 1.1** | [`LICENSE-OFL.txt`](LICENSE-OFL.txt) |

Each released font bundle includes its upstream copyright notices and `OFL.txt`, and uses an original family name that does not reuse any upstream Reserved Font Name (RFN).
