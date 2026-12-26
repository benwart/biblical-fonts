(function (root, factory) {
  "use strict";
  const api = factory();
  if (typeof module !== "undefined" && module.exports) {
    module.exports = api;
  }
  if (root && typeof root === "object") {
    root.LectioTtsPreprocess = api;
  }
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  const MAX_TTS_CHARS = 1000;

  const VOICE_BY_LANG = Object.freeze({
    greek: "grc",
    hebrew: "he",
    latin: "it",
  });

  const LANG_ALIASES = Object.freeze({
    greek: "greek",
    grc: "greek",
    hebrew: "hebrew",
    he: "hebrew",
    latin: "latin",
    la: "latin",
  });

  const MACRON_MAP = Object.freeze({
    "\u0101": "a",
    "\u0113": "e",
    "\u012B": "i",
    "\u014D": "o",
    "\u016B": "u",
    "\u0233": "y",
    "\u0100": "A",
    "\u0112": "E",
    "\u012A": "I",
    "\u014C": "O",
    "\u016A": "U",
    "\u0232": "Y",
  });

  const DIAERESIS_MAP = Object.freeze({
    "\u00EB": "e",
    "\u00EF": "i",
    "\u00CB": "E",
    "\u00CF": "I",
  });

  function preserveCase(sample, replacement) {
    if (sample === sample.toUpperCase() && sample !== sample.toLowerCase()) {
      return replacement.toUpperCase();
    }
    if (sample[0] === sample[0].toUpperCase() && sample[0] !== sample[0].toLowerCase()) {
      return replacement[0].toUpperCase() + replacement.slice(1);
    }
    return replacement;
  }

  function preprocessGreek(raw) {
    let text = raw.normalize("NFC");
    // Ano teleia (U+00B7) and Greek raised dot (U+0387) -> comma pause
    text = text.replace(/[\u00B7\u0387]/g, ", ");
    // Greek question mark (U+037E, normalized by NFC to ';') -> ASCII question mark
    text = text.replace(/[\u037E;]/g, "?");
    // Modifier apostrophe (U+02BC), koronis (U+1FBD), right single quote (U+2019), psili (U+1FBF)
    text = text.replace(/[\u02BC\u1FBD\u1FBF\u2019]/g, "'");
    // Normalize whitespace
    text = text.replace(/\s+/g, " ").trim();
    return text;
  }

  function preprocessHebrew(raw) {
    // Strip te'amim (U+0591-U+05AF), meteg/silluq (U+05BD), paseq (U+05C0)
    let text = raw.replace(/[\u0591-\u05AF\u05BD\u05C0]/g, "");
    // Maqaf (U+05BE) -> space
    text = text.replace(/\u05BE/g, " ");
    // Sof pasuq (U+05C3) -> period + space
    text = text.replace(/\u05C3/g, ". ");
    // Normalize whitespace while keeping consonants, niqqud, dagesh, shin/sin dots intact
    text = text.replace(/\s+/g, " ").trim();
    return text;
  }

  function preprocessLatin(raw) {
    let text = raw.normalize("NFC");

    // Strip macrons while preserving acute stress accents
    text = text.replace(/[\u0100\u0101\u0112\u0113\u012A\u012B\u014C\u014D\u016A\u016B\u0232\u0233]/g, function (ch) {
      return MACRON_MAP[ch] || ch;
    });

    // Ligatures ae/oe (with or without acute) -> e/é
    text = text.replace(/\u01FC/g, "\u00C9"); // Ǽ -> É
    text = text.replace(/\u01FD/g, "\u00E9"); // ǽ -> é
    text = text.replace(/\u00C6/g, "E"); // Æ -> E
    text = text.replace(/\u00E6/g, "e"); // æ -> e
    text = text.replace(/\u0152/g, "E"); // Œ -> E
    text = text.replace(/\u0153/g, "e"); // œ -> e

    // Unligatured ae/oe -> e (diaeresis ë blocks monophthongization automatically since e != ë)
    text = text.replace(/([AaOo])([Ee])/g, function (match) {
      return preserveCase(match, "e");
    });

    // Strip diaeresis after blocking monophthongization (e.g., Israël -> Israel, Míchaël -> Míchael)
    text = text.replace(/[\u00CB\u00CF\u00EB\u00EF]/g, function (ch) {
      return DIAERESIS_MAP[ch] || ch;
    });

    // Ecclesiastical exceptions: whole-word mihi -> miki, prefix nihil* -> nikil*
    text = text.replace(/\bmihi\b/gi, function (match) {
      return preserveCase(match, "miki");
    });
    text = text.replace(/\bnihil/gi, function (match) {
      return preserveCase(match, "nikil");
    });

    // Greek digraph loans: ph -> f, th -> t
    text = text.replace(/ph/gi, function (match) {
      return preserveCase(match, "f");
    });
    text = text.replace(/th/gi, function (match) {
      return preserveCase(match, "t");
    });

    // ch before back vowels, consonants, or word end -> k (Italian ch before e/i is already /k/)
    text = text.replace(/ch(?![ei\u00E9\u00EDEI\u00C9\u00CD])/gi, function (match) {
      return preserveCase(match, "k");
    });

    // xc before front vowel (e/i/y, with or without acute) -> ksc (Italian sc+e/i = /ʃ/)
    text = text.replace(/xc(?=[ei\u00E9\u00EDy\u00FDEI\u00C9\u00CDY\u00DD])/gi, function (match) {
      return preserveCase(match, "ksc");
    });

    // Unaccented ti + vowel -> tsi, except after s/t/x and except whole word totius
    text = text.replace(
      /[A-Za-z\u00C0-\u024F]+/g,
      function (word) {
        if (word.toLowerCase() === "totius") {
          return word;
        }
        return word.replace(
          /(^|[^stxSTX])(ti)(?=[aeiouy\u00E1\u00E9\u00ED\u00F3\u00FA\u00FD\u00E0\u00E8\u00EC\u00F2\u00F9AEIOUY\u00C1\u00C9\u00CD\u00D3\u00DA\u00DD\u00C0\u00C8\u00CC\u00D2\u00D9])/gi,
          function (_full, prefix, ti) {
            return prefix + preserveCase(ti, "tsi");
          }
        );
      }
    );

    text = text.replace(/\s+/g, " ").trim();
    return text;
  }

  function resolveLang(lang) {
    const key = typeof lang === "string" ? lang.trim().toLowerCase() : "";
    return LANG_ALIASES[key] || "latin";
  }

  function prepareTtsInput(rawText, lang) {
    const canonicalLang = resolveLang(lang);
    const voice = VOICE_BY_LANG[canonicalLang];
    const source = rawText == null ? "" : String(rawText);
    const trimmed = source.trim();

    if (!trimmed) {
      return { text: "", voice: voice, truncated: false, empty: true };
    }

    let truncated = false;
    let bounded = trimmed;
    if (bounded.length > MAX_TTS_CHARS) {
      bounded = bounded.slice(0, MAX_TTS_CHARS);
      truncated = true;
    }

    let processed;
    if (canonicalLang === "greek") {
      processed = preprocessGreek(bounded);
    } else if (canonicalLang === "hebrew") {
      processed = preprocessHebrew(bounded);
    } else {
      processed = preprocessLatin(bounded);
    }

    if (!processed) {
      return { text: "", voice: voice, truncated: truncated, empty: true };
    }

    return {
      text: processed,
      voice: voice,
      truncated: truncated,
      empty: false,
    };
  }

  return Object.freeze({
    MAX_TTS_CHARS: MAX_TTS_CHARS,
    VOICE_BY_LANG: VOICE_BY_LANG,
    preprocessGreek: preprocessGreek,
    preprocessHebrew: preprocessHebrew,
    preprocessLatin: preprocessLatin,
    prepareTtsInput: prepareTtsInput,
  });
});
