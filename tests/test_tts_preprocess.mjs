import assert from "node:assert/strict";
import { createRequire } from "node:module";
import test from "node:test";

const require = createRequire(import.meta.url);
const {
  MAX_TTS_CHARS,
  prepareTtsInput,
  preprocessGreek,
  preprocessHebrew,
  preprocessLatin,
} = require("../docs/javascripts/tts-preprocess.js");

test("MAX_TTS_CHARS is 1000", () => {
  assert.equal(MAX_TTS_CHARS, 1000);
});

test("empty and whitespace-only inputs return empty=true", () => {
  for (const lang of ["greek", "hebrew", "latin"]) {
    const res = prepareTtsInput("   \n\t  ", lang);
    assert.equal(res.empty, true);
    assert.equal(res.text, "");
    assert.equal(res.truncated, false);
  }
  assert.equal(prepareTtsInput("", "latin").empty, true);
  assert.equal(prepareTtsInput(null, "greek").empty, true);
});

test("voice mapping for greek, hebrew, latin", () => {
  assert.equal(prepareTtsInput("λόγος", "greek").voice, "grc");
  assert.equal(prepareTtsInput("שָׁלוֹם", "hebrew").voice, "he");
  assert.equal(prepareTtsInput("Verbum", "latin").voice, "it");
});

test("input length clamp enforces MAX_TTS_CHARS = 1000", () => {
  const longText = "a".repeat(1250);
  const res = prepareTtsInput(longText, "latin");
  assert.equal(res.truncated, true);
  assert.equal(res.empty, false);
  assert.equal(res.text.length, 1000);

  const exactText = "a".repeat(1000);
  const resExact = prepareTtsInput(exactText, "latin");
  assert.equal(resExact.truncated, false);
  assert.equal(resExact.text.length, 1000);
});

test("flag-like input is preserved as plain text without throwing", () => {
  const res = prepareTtsInput("--version -v en", "latin");
  assert.equal(res.empty, false);
  assert.equal(res.voice, "it");
  assert.equal(res.text, "--version -v en");
});

test("Greek preprocessor normalizes NFC, punctuation, and apostrophes", () => {
  // NFD decomposed -> NFC
  const nfd = "λο\u0301γος".normalize("NFD");
  assert.equal(preprocessGreek(nfd), "λόγος".normalize("NFC"));

  // Ano teleia (U+00B7), raised dot (U+0387), Greek question mark (U+037E)
  assert.equal(preprocessGreek("κυρίῳ\u00B7 ἀνάγκη\u0387 τίς\u037E"), "κυρίῳ, ἀνάγκη, τίς?");

  // Modifier apostrophe (U+02BC) -> standard ASCII apostrophe
  assert.equal(preprocessGreek("ἀλλ\u02BC ἔχῃ"), "ἀλλ' ἔχῃ");

  // Canonical John 3:16 phrase
  const john316 =
    "Οὕτως γὰρ ἠγάπησεν ὁ θεὸς τὸν κόσμον, ὥστε τὸν υἱὸν τὸν μονογενῆ ἔδωκεν, " +
    "ἵνα πᾶς ὁ πιστεύων εἰς αὐτὸν μὴ ἀπόληται ἀλλʼ ἔχῃ ζωὴν αἰώνιον.";
  const prepared = prepareTtsInput(john316, "greek");
  assert.equal(prepared.voice, "grc");
  assert.equal(prepared.empty, false);
  assert.ok(prepared.text.includes("ἀλλ' ἔχῃ"));
});

test("Hebrew preprocessor strips te'amim/meteg/paseq, converts maqaf/sof pasuq, preserves niqqud", () => {
  // Genesis 1:1 with te'amim, meteg, sof pasuq
  const gen1 = "בְּרֵאשִׁ֖ית בָּרָ֣א אֱלֹהִ֑ים אֵ֥ת הַשָּׁמַ֖יִם וְאֵ֥ת הָאָֽרֶץ׃";
  const out = preprocessHebrew(gen1);

  // No cantillation (U+0591-U+05AF), meteg (U+05BD), paseq (U+05C0), maqaf (U+05BE), sof pasuq (U+05C3)
  assert.equal(/[\u0591-\u05AF\u05BD\u05C0\u05BE\u05C3]/.test(out), false);
  // Preserves niqqud, dagesh, shin dot
  assert.ok(out.includes("\u05BC")); // dagesh
  assert.ok(out.includes("\u05C1")); // shin dot
  assert.ok(out.includes("\u05B0")); // sheva
  assert.ok(out.endsWith("."));

  // Maqaf -> space, paseq stripped
  const shema = "יְהוָ֥ה \u05C0 אֶחָֽד׃ בְּכָל\u05BEלְבָבְךָ֥";
  const outShema = preprocessHebrew(shema);
  assert.equal(/[\u0591-\u05AF\u05BD\u05C0\u05BE\u05C3]/.test(outShema), false);
  assert.ok(outShema.includes("בְּכָל לְבָבְךָ"));

  // Cantillation-only input becomes empty
  assert.equal(prepareTtsInput("\u0591\u0596\u05BD\u05C0", "hebrew").empty, true);
});

test("Ecclesiastical Latin preprocessor handles all canonical words and edge cases", () => {
  // Monophthongs and ligatures
  assert.equal(preprocessLatin("caelum"), "celum");
  assert.equal(preprocessLatin("cælis"), "celis");
  assert.equal(preprocessLatin("cœli"), "celi");
  assert.equal(preprocessLatin("lætáre"), "letáre");
  assert.equal(preprocessLatin("ætérnam"), "etérnam");
  assert.equal(preprocessLatin("ǽ"), "é");

  // Diaeresis blocks monophthongization, then strips diaeresis
  assert.equal(preprocessLatin("Israël"), "Israel");
  assert.equal(preprocessLatin("Míchaël"), "Míkael");

  // Macrons stripped, acute stress accents preserved
  assert.equal(preprocessLatin("In prīncipiō creāvit Deus caelum"), "In principio creavit Deus celum");
  assert.equal(preprocessLatin("regína"), "regína");

  // Native Italian palatals and clusters preserved
  assert.equal(preprocessLatin("ecce"), "ecce");
  assert.equal(preprocessLatin("descéndit"), "descéndit");
  assert.equal(preprocessLatin("Agnus"), "Agnus");

  // xc before front vowel -> ksc
  assert.equal(preprocessLatin("excélsis"), "ekscélsis");
  assert.equal(preprocessLatin("EXCITAT"), "EKSCITAT");

  // Unaccented ti + vowel -> tsi, except after s/t/x and totius
  assert.equal(preprocessLatin("grátia"), "grátsia");
  assert.equal(preprocessLatin("iustítia"), "iustítsia");
  assert.equal(preprocessLatin("óstium"), "óstium");
  assert.equal(preprocessLatin("quæstióne"), "questióne");
  assert.equal(preprocessLatin("totíus"), "totíus");
  assert.equal(preprocessLatin("totius"), "totius");

  // mihi / nihil exceptions (case-preserving)
  assert.equal(preprocessLatin("mihi"), "miki");
  assert.equal(preprocessLatin("Mihi"), "Miki");
  assert.equal(preprocessLatin("nihil"), "nikil");
  assert.equal(preprocessLatin("nihilóminus"), "nikilóminus");

  // Greek loans: ph -> f, th -> t, ch before back vowel/consonant -> k
  assert.equal(preprocessLatin("Christus"), "Kristus");
  assert.equal(preprocessLatin("archángelus"), "arkángelus");
  assert.equal(preprocessLatin("prophéta"), "proféta");
  assert.equal(preprocessLatin("thrónus"), "trónus");
  // ch before e/i stays ch for Italian /k/
  assert.equal(preprocessLatin("cherubim"), "cherubim");
});
