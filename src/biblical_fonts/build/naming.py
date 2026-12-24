"""RFN stripping and OpenType name/OS2/head metadata rewriting for Lectio Latin."""

from __future__ import annotations

from fontTools.ttLib import TTFont

WIN_PLATFORM_ID = 3
WIN_UNICODE_BMP_ENC_ID = 1
WIN_EN_US_LANG_ID = 0x0409

LECTIO_LATIN_NAME_RECORDS: dict[int, str] = {
    0: (
        "Copyright 2014-2023 Adobe; Copyright 2026 Lectio Fonts Contributors. "
        "Licensed under SIL OFL 1.1."
    ),
    1: "Lectio Latin",
    2: "Regular",
    3: "0.100;LECT;LectioLatin-Regular",
    4: "Lectio Latin Regular",
    5: "Version 0.100",
    6: "LectioLatin-Regular",
    8: "Lectio Fonts",
    9: "Lectio Fonts Contributors",
    11: "https://github.com/benwart/biblical-fonts",
    12: "https://github.com/benwart/biblical-fonts",
    13: "This Font Software is licensed under the SIL Open Font License, Version 1.1.",
    14: "https://openfontlicense.org",
}

LECTIO_VENDOR_ID = "LECT"
LECTIO_FONT_REVISION = 0.100


def apply_lectio_latin_naming(font: TTFont) -> None:
    """Strip upstream RFN strings and set Lectio Latin metadata tables."""
    name_table = font["name"]
    name_table.names = []
    for name_id, value in LECTIO_LATIN_NAME_RECORDS.items():
        name_table.setName(
            value,
            name_id,
            WIN_PLATFORM_ID,
            WIN_UNICODE_BMP_ENC_ID,
            WIN_EN_US_LANG_ID,
        )

    font["OS/2"].achVendID = LECTIO_VENDOR_ID
    font["head"].fontRevision = LECTIO_FONT_REVISION

    if "DSIG" in font:
        del font["DSIG"]

    assert_no_reserved_font_name(font, reserved="source")


def assert_no_reserved_font_name(font: TTFont, *, reserved: str) -> None:
    """Verify no name table record contains the upstream reserved font name."""
    needle = reserved.lower()
    for record in font["name"].names:
        text = record.toUnicode()
        if needle in text.lower():
            raise ValueError(
                f"Reserved font name {reserved!r} found in nameID {record.nameID}: {text!r}"
            )
