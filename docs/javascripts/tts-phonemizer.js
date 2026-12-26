(function (root, factory) {
  "use strict";
  const api = factory();
  if (typeof module !== "undefined" && module.exports) {
    module.exports = api;
  }
  if (root && typeof root === "object") {
    root.LectioTtsPhonemizer = api;
  }
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  const MAX_TTS_CHARS = 1000;

  const VOICE_META = Object.freeze({
    latin: Object.freeze({
      id: "latin",
      label: "Ecclesiastical Latin (Paola)",
      approxBytes: 63221984,
    }),
    greek: Object.freeze({
      id: "greek",
      label: "Biblical Greek (Rapunzelina)",
      approxBytes: 63221984,
    }),
    hebrew: Object.freeze({
      id: "hebrew",
      label: "Biblical Hebrew (Thorsten)",
      approxBytes: 63221984,
    }),
  });

  const LANG_ALIASES = Object.freeze({
    greek: "greek",
    grc: "greek",
    hebrew: "hebrew",
    he: "hebrew",
    latin: "latin",
    la: "latin",
  });

  // IPA voiced velar stop (U+0261), required by Piper VITS models (never ASCII 'g')
  const IPA_G = "\u0261";
  const IPA_STRESS = "\u02C8";
  const IPA_LONG = "\u02D0";

  // ---------------------------------------------------------------------------
  // Greek (Koine / Erasmian)
  // ---------------------------------------------------------------------------

  const GREEK_DIPHTHONGS = Object.freeze({
    "\u03B1\u03B9": "ai",
    "\u03B5\u03B9": "ei",
    "\u03BF\u03B9": "oi",
    "\u03C5\u03B9": "ui",
    "\u03B1\u03C5": "au",
    "\u03B5\u03C5": "eu",
    "\u03B7\u03C5": "e" + IPA_LONG + "u",
    "\u03BF\u03C5": "u" + IPA_LONG,
  });

  const GREEK_VOWELS = Object.freeze({
    "\u03B1": "a",
    "\u03B5": "e",
    "\u03B7": "e" + IPA_LONG,
    "\u03B9": "i",
    "\u03BF": "o",
    "\u03C5": "u",
    "\u03C9": "o" + IPA_LONG,
  });

  const GREEK_CONSONANTS = Object.freeze({
    "\u03B2": "b",
    "\u03B3": IPA_G,
    "\u03B4": "d",
    "\u03B6": "dz",
    "\u03B8": "\u03B8",
    "\u03BA": "k",
    "\u03BB": "l",
    "\u03BC": "m",
    "\u03BD": "n",
    "\u03BE": "ks",
    "\u03C0": "p",
    "\u03C1": "r",
    "\u03C3": "s",
    "\u03C2": "s",
    "\u03C4": "t",
    "\u03C6": "f",
    "\u03C7": "x",
    "\u03C8": "ps",
  });

  const GREEK_VOICED_AFTER_SIGMA = new Set(["\u03B2", "\u03B3", "\u03B4", "\u03BC"]);

  function parseGreekWord(word) {
    const clusters = [];
    for (const ch of word) {
      const nfd = ch.normalize("NFD");
      if (!nfd) {
        continue;
      }
      let base = nfd[0].toLowerCase();
      if (base === "\u03C2") {
        base = "\u03C3";
      }
      let hasRough = false;
      let hasAccent = false;
      let hasDiaeresis = false;
      let hasIotaSub = false;
      for (let i = 1; i < nfd.length; i++) {
        const mark = nfd[i];
        if (mark === "\u0314") {
          hasRough = true;
        } else if (mark === "\u0301" || mark === "\u0300" || mark === "\u0342") {
          hasAccent = true;
        } else if (mark === "\u0308") {
          hasDiaeresis = true;
        } else if (mark === "\u0345") {
          hasIotaSub = true;
        }
      }
      if (base in GREEK_VOWELS || base in GREEK_CONSONANTS) {
        clusters.push({
          base: base,
          hasRough: hasRough,
          hasAccent: hasAccent,
          hasDiaeresis: hasDiaeresis,
          hasIotaSub: hasIotaSub,
        });
      }
    }
    return clusters;
  }

  function phonemizeGreekWord(word) {
    const clusters = parseGreekWord(word);
    if (clusters.length === 0) {
      return "";
    }

    let out = "";
    let i = 0;

    // Rough breathing on initial vowel/diphthong or initial rho
    const first = clusters[0];
    const second = clusters.length > 1 ? clusters[1] : null;
    const startsWithDiphthong =
      second !== null &&
      !second.hasDiaeresis &&
      first.base + second.base in GREEK_DIPHTHONGS;

    if (
      (first.base in GREEK_VOWELS &&
        (first.hasRough || (startsWithDiphthong && second.hasRough))) ||
      (first.base === "\u03C1" && first.hasRough)
    ) {
      out += "h";
    }

    while (i < clusters.length) {
      const cur = clusters[i];
      const next = i + 1 < clusters.length ? clusters[i + 1] : null;

      // Proper diphthongs (blocked by diaeresis on second vowel)
      if (next && !next.hasDiaeresis) {
        const pair = cur.base + next.base;
        if (pair in GREEK_DIPHTHONGS) {
          if (cur.hasAccent || next.hasAccent) {
            out += IPA_STRESS;
          }
          out += GREEK_DIPHTHONGS[pair];
          i += 2;
          continue;
        }
      }

      // Single vowels
      if (cur.base in GREEK_VOWELS) {
        if (cur.hasAccent) {
          out += IPA_STRESS;
        }
        out += GREEK_VOWELS[cur.base];
        i += 1;
        continue;
      }

      // Gamma nasal clusters: γγ, γκ, γξ, γχ
      if (cur.base === "\u03B3" && next) {
        if (next.base === "\u03B3") {
          out += "\u014B" + IPA_G;
          i += 2;
          continue;
        }
        if (next.base === "\u03BA") {
          out += "\u014Bk";
          i += 2;
          continue;
        }
        if (next.base === "\u03BE") {
          out += "\u014Bks";
          i += 2;
          continue;
        }
        if (next.base === "\u03C7") {
          out += "\u014Bx";
          i += 2;
          continue;
        }
      }

      // Sigma voiced before β/γ/δ/μ
      if (cur.base === "\u03C3" && next && GREEK_VOICED_AFTER_SIGMA.has(next.base)) {
        out += "z";
        i += 1;
        continue;
      }

      if (cur.base in GREEK_CONSONANTS) {
        out += GREEK_CONSONANTS[cur.base];
      }
      i += 1;
    }

    return out;
  }

  function phonemizeGreek(raw) {
    let text = String(raw || "").normalize("NFC");
    // Ano teleia / Greek raised dot -> comma pause
    text = text.replace(/[\u00B7\u0387]/g, ", ");
    // Greek question mark -> ASCII question mark
    text = text.replace(/[\u037E;]/g, "?");
    // Strip elision/apostrophe marks
    text = text.replace(/[\u02BC\u1FBD\u1FBF\u2019']/g, "");

    const tokens = text.match(/[\u0370-\u03FF\u1F00-\u1FFF]+|[.,?!]/g);
    if (!tokens) {
      return "";
    }

    const parts = [];
    for (const tok of tokens) {
      if (tok === "." || tok === "," || tok === "?" || tok === "!") {
        if (parts.length > 0) {
          parts[parts.length - 1] += tok;
        }
      } else {
        const ipa = phonemizeGreekWord(tok);
        if (ipa) {
          parts.push(ipa);
        }
      }
    }
    return parts.join(" ").replace(/\s+/g, " ").trim();
  }

  // ---------------------------------------------------------------------------
  // Hebrew (Pointed Biblical Hebrew)
  // ---------------------------------------------------------------------------

  const HEBREW_VOWEL_IPA = Object.freeze({
    "\u05B7": "a", // patah
    "\u05B8": "a", // qamats
    "\u05B2": "a", // hataf patah
    "\u05C7": "o", // qamats qatan
    "\u05B9": "o", // holam
    "\u05BA": "o", // holam haser for vav
    "\u05B3": "o", // hataf qamats
    "\u05B5": "e", // tsere
    "\u05B6": "\u025B", // segol
    "\u05B1": "\u025B", // hataf segol
    "\u05B4": "i", // hiriq
    "\u05BB": "u", // qubuts
  });

  const HEBREW_MATER_YOD_PREV = new Set(["\u05B4", "\u05B5", "\u05B6"]);

  function isHebrewConsonant(code) {
    return code >= 0x05d0 && code <= 0x05ea;
  }

  function isHebrewMark(code) {
    return (
      (code >= 0x05b0 && code <= 0x05bc) ||
      code === 0x05c1 ||
      code === 0x05c2 ||
      code === 0x05c7
    );
  }

  function parseHebrewWord(word) {
    const clusters = [];
    for (let i = 0; i < word.length; i++) {
      const ch = word[i];
      const code = ch.charCodeAt(0);
      if (isHebrewConsonant(code)) {
        clusters.push({
          base: ch,
          dagesh: false,
          shinDot: false,
          sinDot: false,
          hasSheva: false,
          vowels: [],
        });
      } else if (isHebrewMark(code) && clusters.length > 0) {
        const cur = clusters[clusters.length - 1];
        if (ch === "\u05BC") {
          cur.dagesh = true;
        } else if (ch === "\u05C1") {
          cur.shinDot = true;
        } else if (ch === "\u05C2") {
          cur.sinDot = true;
        } else if (ch === "\u05B0") {
          cur.hasSheva = true;
        } else if (ch in HEBREW_VOWEL_IPA) {
          cur.vowels.push(ch);
        }
      }
    }
    return clusters;
  }

  function hebrewConsonantIpa(cluster) {
    switch (cluster.base) {
      case "\u05D0": // alef
      case "\u05E2": // ayin
        return "";
      case "\u05D1": // bet
        return cluster.dagesh ? "b" : "v";
      case "\u05D2": // gimel
        return IPA_G;
      case "\u05D3": // dalet
        return "d";
      case "\u05D4": // he
        return "h";
      case "\u05D5": // vav
        return "v";
      case "\u05D6": // zayin
        return "z";
      case "\u05D7": // het
        return "x";
      case "\u05D8": // tet
        return "t";
      case "\u05D9": // yod
        return "j";
      case "\u05DB": // kaf
      case "\u05DA": // final kaf
        return cluster.dagesh ? "k" : "x";
      case "\u05DC": // lamed
        return "l";
      case "\u05DE": // mem
      case "\u05DD": // final mem
        return "m";
      case "\u05E0": // nun
      case "\u05DF": // final nun
        return "n";
      case "\u05E1": // samekh
        return "s";
      case "\u05E4": // pe
      case "\u05E3": // final pe
        return cluster.dagesh ? "p" : "f";
      case "\u05E6": // tsadi
      case "\u05E5": // final tsadi
        return "ts";
      case "\u05E7": // qof
        return "k";
      case "\u05E8": // resh
        return "\u0281"; // ʁ
      case "\u05E9": // shin / sin
        return cluster.sinDot ? "s" : "\u0283"; // ʃ
      case "\u05EA": // tav
        return "t";
      default:
        return "";
    }
  }

  function phonemizeHebrewWord(word) {
    const clusters = parseHebrewWord(word);
    if (clusters.length === 0) {
      return "";
    }

    let out = "";
    let prevEndedVowelIpa = "";
    let prevLastVowelMark = "";
    let prevHadSheva = false;
    let prevWasSilentSheva = false;

    for (let i = 0; i < clusters.length; i++) {
      const cur = clusters[i];
      const isLast = i === clusters.length - 1;
      const hasVowels = cur.vowels.length > 0;

      // Silent word-final He without mappiq (dagesh) and without vowel/sheva
      if (isLast && cur.base === "\u05D4" && !cur.dagesh && !hasVowels && !cur.hasSheva) {
        continue;
      }

      // Silent Yod as mater lectionis after hiriq / tsere / segol
      if (
        cur.base === "\u05D9" &&
        !hasVowels &&
        !cur.hasSheva &&
        !cur.dagesh &&
        HEBREW_MATER_YOD_PREV.has(prevLastVowelMark)
      ) {
        continue;
      }

      // Shuruq: vav with dagesh and no other vowel/sheva -> 'u'
      if (cur.base === "\u05D5" && cur.dagesh && !hasVowels && !cur.hasSheva) {
        out += "u";
        prevEndedVowelIpa = "u";
        prevLastVowelMark = "\u05BB";
        prevHadSheva = false;
        prevWasSilentSheva = false;
        continue;
      }

      // Holam male: vav with holam only and no dagesh/sheva -> 'o'
      if (
        cur.base === "\u05D5" &&
        !cur.dagesh &&
        !cur.hasSheva &&
        cur.vowels.length === 1 &&
        (cur.vowels[0] === "\u05B9" || cur.vowels[0] === "\u05BA")
      ) {
        out += "o";
        prevEndedVowelIpa = "o";
        prevLastVowelMark = "\u05B9";
        prevHadSheva = false;
        prevWasSilentSheva = false;
        continue;
      }

      // Furtive patah: word-final חַ / עַ / הַּ after a non-'a' vowel
      if (
        isLast &&
        cur.vowels.length === 1 &&
        cur.vowels[0] === "\u05B7" &&
        !cur.hasSheva &&
        (cur.base === "\u05D7" ||
          cur.base === "\u05E2" ||
          (cur.base === "\u05D4" && cur.dagesh)) &&
        prevEndedVowelIpa &&
        prevEndedVowelIpa !== "a"
      ) {
        out += "a" + hebrewConsonantIpa(cur);
        prevEndedVowelIpa = "";
        prevLastVowelMark = "";
        prevHadSheva = false;
        prevWasSilentSheva = false;
        continue;
      }

      const cons = hebrewConsonantIpa(cur);
      out += cons;

      if (hasVowels) {
        let lastIpa = "";
        let lastMark = "";
        for (const v of cur.vowels) {
          const vIpa = HEBREW_VOWEL_IPA[v] || "";
          out += vIpa;
          if (vIpa) {
            lastIpa = vIpa;
            lastMark = v;
          }
        }
        prevEndedVowelIpa = lastIpa;
        prevLastVowelMark = lastMark;
        prevHadSheva = false;
        prevWasSilentSheva = false;
      } else if (cur.hasSheva) {
        // Vocal sheva: word-initial, after another sheva, or under dagesh-chazak
        const isVocal =
          !isLast &&
          (i === 0 || prevHadSheva || (cur.dagesh && !prevWasSilentSheva));
        if (isVocal) {
          out += "\u0259"; // ə
          prevEndedVowelIpa = "\u0259";
          prevLastVowelMark = "";
          prevHadSheva = true;
          prevWasSilentSheva = false;
        } else {
          prevEndedVowelIpa = "";
          prevLastVowelMark = "";
          prevHadSheva = true;
          prevWasSilentSheva = true;
        }
      } else {
        prevEndedVowelIpa = "";
        prevLastVowelMark = "";
        prevHadSheva = false;
        prevWasSilentSheva = false;
      }
    }

    return out;
  }

  function phonemizeHebrew(raw) {
    // Strip te'amim (U+0591-U+05AF), meteg/silluq (U+05BD), paseq (U+05C0), geresh/gershayim
    let text = String(raw || "").replace(/[\u0591-\u05AF\u05BD\u05C0\u05F3\u05F4]/g, "");
    // Maqaf -> space
    text = text.replace(/\u05BE/g, " ");
    // Sof pasuq -> period pause
    text = text.replace(/\u05C3/g, ". ");

    const tokens = text.match(/[\u05B0-\u05BC\u05C1-\u05C2\u05C7\u05D0-\u05EA]+|[.,?!]/g);
    if (!tokens) {
      return "";
    }

    const parts = [];
    for (const tok of tokens) {
      if (tok === "." || tok === "," || tok === "?" || tok === "!") {
        if (parts.length > 0) {
          parts[parts.length - 1] += tok;
        }
      } else {
        const ipa = phonemizeHebrewWord(tok);
        if (ipa) {
          parts.push(ipa);
        }
      }
    }
    return parts.join(" ").replace(/\s+/g, " ").trim();
  }

  // ---------------------------------------------------------------------------
  // Latin (Ecclesiastical)
  // ---------------------------------------------------------------------------

  const LATIN_MACRON_MAP = Object.freeze({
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

  const LATIN_ACUTE_TO_BASE = Object.freeze({
    "\u00E1": "a",
    "\u00E9": "e",
    "\u00ED": "i",
    "\u00F3": "o",
    "\u00FA": "u",
    "\u00FD": "y",
  });

  const LATIN_FRONT_VOWELS = new Set(["e", "i", "y"]);
  const LATIN_VOWELS = new Set(["a", "e", "i", "o", "u", "y"]);

  function phonemizeLatinWord(rawWord) {
    let w = rawWord.normalize("NFC");

    // Strip macrons
    w = w.replace(
      /[\u0100\u0101\u0112\u0113\u012A\u012B\u014C\u014D\u016A\u016B\u0232\u0233]/g,
      function (ch) {
        return LATIN_MACRON_MAP[ch] || ch;
      }
    );

    w = w.toLowerCase();

    // Ligatures ae / oe (preserving acute on ǽ)
    w = w.replace(/\u01FD/g, "\u00E9"); // ǽ -> é
    w = w.replace(/[\u00E6\u0153]/g, "e"); // æ, œ -> e

    // Unligatured ae / oe -> e (diaeresis ë blocks monophthongization)
    w = w.replace(/([ao])(\u00E9)/g, "\u00E9");
    w = w.replace(/([\u00E1\u00F3])e/g, "\u00E9");
    w = w.replace(/[ao]e/g, "e");

    // Strip diaeresis after monophthongization check
    w = w.replace(/\u00EB/g, "e").replace(/\u00EF/g, "i");

    // Normalize grave accents to plain vowels if present
    w = w
      .replace(/\u00E0/g, "a")
      .replace(/\u00E8/g, "e")
      .replace(/\u00EC/g, "i")
      .replace(/\u00F2/g, "o")
      .replace(/\u00F9/g, "u");

    // Ecclesiastical exceptions: whole-word mihi -> miki, prefix nihil* -> nikil*
    const plain = w.replace(/[\u00E1\u00E9\u00ED\u00F3\u00FA\u00FD]/g, function (ch) {
      return LATIN_ACUTE_TO_BASE[ch] || ch;
    });
    const isTotius = plain === "totius";
    if (plain === "mihi") {
      w = w.replace("h", "k");
    } else if (plain.startsWith("nihil")) {
      w = w.replace("h", "k");
    }

    // Build array of { ch, acute }
    const letters = [];
    for (const ch of w) {
      if (ch in LATIN_ACUTE_TO_BASE) {
        letters.push({ ch: LATIN_ACUTE_TO_BASE[ch], acute: true });
      } else if (ch >= "a" && ch <= "z") {
        letters.push({ ch: ch, acute: false });
      }
    }

    let out = "";
    let i = 0;
    while (i < letters.length) {
      const cur = letters[i];
      const next = i + 1 < letters.length ? letters[i + 1] : null;
      const next2 = i + 2 < letters.length ? letters[i + 2] : null;
      const prev = i > 0 ? letters[i - 1] : null;

      // Digraphs: ph, th, ch, qu, gn
      if (cur.ch === "p" && next && next.ch === "h") {
        out += "f";
        i += 2;
        continue;
      }
      if (cur.ch === "t" && next && next.ch === "h") {
        out += "t";
        i += 2;
        continue;
      }
      if (cur.ch === "c" && next && next.ch === "h") {
        out += "k";
        i += 2;
        continue;
      }
      if (cur.ch === "q" && next && next.ch === "u") {
        out += "kw";
        i += 2;
        continue;
      }
      if (cur.ch === "g" && next && next.ch === "n") {
        out += "\u0272"; // ɲ
        i += 2;
        continue;
      }

      // xc + front vowel -> kʃ
      if (
        cur.ch === "x" &&
        next &&
        next.ch === "c" &&
        next2 &&
        LATIN_FRONT_VOWELS.has(next2.ch)
      ) {
        out += "k\u0283";
        i += 2;
        continue;
      }

      // sc + front vowel -> ʃ
      if (
        cur.ch === "s" &&
        next &&
        next.ch === "c" &&
        next2 &&
        LATIN_FRONT_VOWELS.has(next2.ch)
      ) {
        out += "\u0283";
        i += 2;
        continue;
      }

      // cc + front vowel -> ttʃ
      if (
        cur.ch === "c" &&
        next &&
        next.ch === "c" &&
        next2 &&
        LATIN_FRONT_VOWELS.has(next2.ch)
      ) {
        out += "tt\u0283";
        i += 2;
        continue;
      }

      // gg + front vowel -> ddʒ
      if (
        cur.ch === "g" &&
        next &&
        next.ch === "g" &&
        next2 &&
        LATIN_FRONT_VOWELS.has(next2.ch)
      ) {
        out += "dd\u0292";
        i += 2;
        continue;
      }

      // c + front vowel -> tʃ
      if (cur.ch === "c" && next && LATIN_FRONT_VOWELS.has(next.ch)) {
        out += "t\u0283";
        i += 1;
        continue;
      }

      // g + front vowel -> dʒ
      if (cur.ch === "g" && next && LATIN_FRONT_VOWELS.has(next.ch)) {
        out += "d\u0292";
        i += 1;
        continue;
      }

      // Unaccented ti + vowel -> tsi (except after s/t/x and except totius)
      if (
        !isTotius &&
        cur.ch === "t" &&
        next &&
        next.ch === "i" &&
        !next.acute &&
        next2 &&
        LATIN_VOWELS.has(next2.ch) &&
        (!prev || (prev.ch !== "s" && prev.ch !== "t" && prev.ch !== "x"))
      ) {
        out += "ts";
        i += 1;
        continue;
      }

      // Silent h
      if (cur.ch === "h") {
        i += 1;
        continue;
      }

      // Single letters
      if (cur.ch === "x") {
        out += "ks";
      } else if (cur.ch === "z") {
        out += "dz";
      } else if (cur.ch === "c") {
        out += "k";
      } else if (cur.ch === "g") {
        out += IPA_G;
      } else if (cur.ch === "y") {
        out += (cur.acute ? IPA_STRESS : "") + "i";
      } else if (LATIN_VOWELS.has(cur.ch)) {
        out += (cur.acute ? IPA_STRESS : "") + cur.ch;
      } else {
        out += cur.ch;
      }
      i += 1;
    }

    return out;
  }

  function phonemizeLatin(raw) {
    const text = String(raw || "").normalize("NFC");
    const tokens = text.match(/[A-Za-z\u00C0-\u024F]+|[.,?!]/g);
    if (!tokens) {
      return "";
    }

    const parts = [];
    for (const tok of tokens) {
      if (tok === "." || tok === "," || tok === "?" || tok === "!") {
        if (parts.length > 0) {
          parts[parts.length - 1] += tok;
        }
      } else {
        const ipa = phonemizeLatinWord(tok);
        if (ipa) {
          parts.push(ipa);
        }
      }
    }
    return parts.join(" ").replace(/\s+/g, " ").trim();
  }

  // ---------------------------------------------------------------------------
  // Public pipeline helpers
  // ---------------------------------------------------------------------------

  const SENTENCE_END_RE = /[.?!\u037E\u05C3]$/;
  const CLAUSE_PAUSE_RE = /[,;:\u00B7\u0387]$/;

  function resolveLang(lang) {
    const key = typeof lang === "string" ? lang.trim().toLowerCase() : "";
    return Object.prototype.hasOwnProperty.call(LANG_ALIASES, key)
      ? LANG_ALIASES[key]
      : "latin";
  }

  function phonemizeForLang(text, canonicalLang) {
    if (canonicalLang === "greek") {
      return phonemizeGreek(text);
    }
    if (canonicalLang === "hebrew") {
      return phonemizeHebrew(text);
    }
    return phonemizeLatin(text);
  }

  function computeWordWeight(wordIpa, rawWord) {
    const spoken = String(wordIpa || "").replace(/[.,?!\s]+/g, "");
    let weight = Math.max(1, Array.from(spoken).length);
    const raw = String(rawWord || "");
    const ipa = String(wordIpa || "");
    if (SENTENCE_END_RE.test(raw) || /[.?!]$/.test(ipa)) {
      weight += 2.5;
    } else if (CLAUSE_PAUSE_RE.test(raw) || /,$/.test(ipa)) {
      weight += 1.5;
    }
    return weight;
  }

  function tokenizeTtsChunks(rawText, lang) {
    const canonicalLang = resolveLang(lang);
    const source = rawText == null ? "" : String(rawText);
    const firstNonSpace = source.search(/\S/);

    if (firstNonSpace === -1) {
      return {
        ipa: "",
        lang: canonicalLang,
        truncated: false,
        empty: true,
        words: [],
        chunks: [],
      };
    }

    const trimmed = source.trim();
    let truncated = false;
    let bounded = trimmed;
    if (bounded.length > MAX_TTS_CHARS) {
      bounded = bounded.slice(0, MAX_TTS_CHARS);
      truncated = true;
    }

    const words = [];
    const chunks = [];
    let currentWords = [];
    const wordRe = /\S+/g;
    let match;

    while ((match = wordRe.exec(bounded)) !== null) {
      const tokenText = match[0];
      const start = firstNonSpace + match.index;
      const end = start + tokenText.length;
      const wordIpa = phonemizeForLang(tokenText, canonicalLang);

      if (!wordIpa) {
        if (currentWords.length > 0 && SENTENCE_END_RE.test(tokenText)) {
          chunks.push({
            ipa: currentWords.map(function (w) { return w.ipa; }).join(" "),
            words: currentWords,
          });
          currentWords = [];
        }
        continue;
      }

      const wordEntry = {
        start: start,
        end: end,
        text: tokenText,
        ipa: wordIpa,
        weight: computeWordWeight(wordIpa, tokenText),
      };
      words.push(wordEntry);
      currentWords.push(wordEntry);

      if (/[.?!]$/.test(wordIpa) || SENTENCE_END_RE.test(tokenText)) {
        chunks.push({
          ipa: currentWords.map(function (w) { return w.ipa; }).join(" "),
          words: currentWords,
        });
        currentWords = [];
      }
    }

    if (currentWords.length > 0) {
      chunks.push({
        ipa: currentWords.map(function (w) { return w.ipa; }).join(" "),
        words: currentWords,
      });
    }

    const ipa = chunks
      .map(function (c) { return c.ipa; })
      .join(" ")
      .replace(/\s+/g, " ")
      .trim();

    if (!ipa) {
      return {
        ipa: "",
        lang: canonicalLang,
        truncated: truncated,
        empty: true,
        words: [],
        chunks: [],
      };
    }

    return {
      ipa: ipa,
      lang: canonicalLang,
      truncated: truncated,
      empty: false,
      words: words,
      chunks: chunks,
    };
  }

  function distributeChunkTimings(chunks, chunkDurationsSec, silenceSec) {
    const timings = [];
    const gapSec =
      typeof silenceSec === "number" && Number.isFinite(silenceSec) && silenceSec > 0
        ? silenceSec
        : 0;
    let offsetSec = 0;

    for (let c = 0; c < chunks.length; c++) {
      const durationSec = Number(chunkDurationsSec[c]) || 0;
      const chunk = chunks[c];
      const chunkWords =
        chunk && Array.isArray(chunk.words) ? chunk.words : [];

      if (chunkWords.length > 0 && durationSec > 0) {
        let totalWeight = 0;
        for (let i = 0; i < chunkWords.length; i++) {
          const w = Number(chunkWords[i].weight);
          totalWeight += Number.isFinite(w) && w > 0 ? w : 1;
        }

        let cursor = offsetSec;
        let cumWeight = 0;
        for (let i = 0; i < chunkWords.length; i++) {
          const word = chunkWords[i];
          const w = Number(word.weight);
          cumWeight += Number.isFinite(w) && w > 0 ? w : 1;
          const isLast = i === chunkWords.length - 1;
          const rawEnd = isLast
            ? offsetSec + durationSec
            : offsetSec + (durationSec * cumWeight) / totalWeight;
          const endSec = Math.max(cursor, rawEnd);
          timings.push({
            start: word.start,
            end: word.end,
            startSec: cursor,
            endSec: endSec,
          });
          cursor = endSec;
        }
      }

      offsetSec += durationSec;
      if (c < chunks.length - 1) {
        offsetSec += gapSec;
      }
    }

    return timings;
  }

  function prepareTtsInput(rawText, lang) {
    return tokenizeTtsChunks(rawText, lang);
  }

  function splitSentences(ipa) {
    const text = String(ipa || "").trim();
    if (!text) {
      return [];
    }
    const rawChunks = text.split(/(?<=[.?!])\s+/);
    const chunks = [];
    for (const chunk of rawChunks) {
      const cleaned = chunk.trim();
      if (cleaned) {
        chunks.push(cleaned);
      }
    }
    return chunks;
  }

  function ipaToPhonemeIds(ipa, phonemeIdMap) {
    const map = phonemeIdMap && typeof phonemeIdMap === "object" ? phonemeIdMap : {};
    const padIds = Array.isArray(map["_"]) ? map["_"] : [0];
    const bosIds = Array.isArray(map["^"]) ? map["^"] : [1];
    const eosIds = Array.isArray(map["$"]) ? map["$"] : [2];

    const ids = [];
    for (const id of bosIds) {
      ids.push(id);
    }

    for (const ch of String(ipa || "")) {
      const mapped = map[ch];
      if (!Array.isArray(mapped)) {
        continue;
      }
      for (const id of mapped) {
        ids.push(id);
      }
      for (const padId of padIds) {
        ids.push(padId);
      }
    }

    for (const id of eosIds) {
      ids.push(id);
    }
    return ids;
  }

  return Object.freeze({
    MAX_TTS_CHARS: MAX_TTS_CHARS,
    VOICE_META: VOICE_META,
    resolveLang: resolveLang,
    phonemizeGreek: phonemizeGreek,
    phonemizeHebrew: phonemizeHebrew,
    phonemizeLatin: phonemizeLatin,
    computeWordWeight: computeWordWeight,
    tokenizeTtsChunks: tokenizeTtsChunks,
    distributeChunkTimings: distributeChunkTimings,
    prepareTtsInput: prepareTtsInput,
    splitSentences: splitSentences,
    ipaToPhonemeIds: ipaToPhonemeIds,
  });
});
