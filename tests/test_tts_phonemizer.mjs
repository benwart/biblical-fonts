import assert from "node:assert/strict";
import fs from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";
import test from "node:test";
import { fileURLToPath, pathToFileURL } from "node:url";

const require = createRequire(import.meta.url);
const __dirname = path.dirname(fileURLToPath(import.meta.url));
const REPO_ROOT = path.resolve(__dirname, "..");
const VENDOR_DIR = path.join(REPO_ROOT, "docs", "assets", "vendor", "neural-tts");

const {
  MAX_TTS_CHARS,
  VOICE_META,
  resolveLang,
  phonemizeGreek,
  phonemizeHebrew,
  phonemizeLatin,
  tokenizeTtsChunks,
  distributeChunkTimings,
  prepareTtsInput,
  splitSentences,
  ipaToPhonemeIds,
} = require("../docs/javascripts/tts-phonemizer.js");

const IPA_G = "\u0261";

test("MAX_TTS_CHARS is 1000 and VOICE_META lists all 3 voices", () => {
  assert.equal(MAX_TTS_CHARS, 1000);
  for (const lang of ["latin", "greek", "hebrew"]) {
    assert.equal(VOICE_META[lang].id, lang);
    assert.equal(typeof VOICE_META[lang].label, "string");
    assert.ok(VOICE_META[lang].approxBytes > 0);
  }
});

test("empty and whitespace-only inputs return empty=true", () => {
  for (const lang of ["greek", "hebrew", "latin"]) {
    const res = prepareTtsInput("   \n\t  ", lang);
    assert.equal(res.empty, true);
    assert.equal(res.ipa, "");
    assert.equal(res.truncated, false);
  }
  assert.equal(prepareTtsInput("", "latin").empty, true);
  assert.equal(prepareTtsInput(null, "greek").empty, true);
});

test("input length clamp enforces MAX_TTS_CHARS = 1000", () => {
  const longText = "a".repeat(1250);
  const res = prepareTtsInput(longText, "latin");
  assert.equal(res.truncated, true);
  assert.equal(res.empty, false);
  assert.equal(res.ipa.length, 1000);

  const exactText = "a".repeat(1000);
  const resExact = prepareTtsInput(exactText, "latin");
  assert.equal(resExact.truncated, false);
  assert.equal(resExact.ipa.length, 1000);
});

test("Greek phonemizer implements Koine/Erasmian IPA without Modern Greek iotacism", () => {
  // Rough breathing on initial vowel, diphthong, and rho
  assert.equal(phonemizeGreek("ὁ"), "ho");
  assert.equal(phonemizeGreek("Οὕτως"), "h\u02C8u\u02D0to\u02D0s");
  assert.equal(phonemizeGreek("υἱὸν"), "hui\u02C8on");
  assert.equal(phonemizeGreek("ῥῆμα"), "hr\u02C8e\u02D0ma");

  // Diphthongs vs diaeresis blocking
  assert.equal(phonemizeGreek("αἰώνιον"), "ai\u02C8o\u02D0nion");
  assert.equal(phonemizeGreek("ἀΐδιος"), "a\u02C8idios");

  // Nasal gamma clusters and IPA ɡ (never ASCII g)
  const angel = phonemizeGreek("ἄγγελος");
  assert.ok(angel.includes("\u014B" + IPA_G));
  assert.equal(angel.includes("g"), false);
  assert.ok(phonemizeGreek("ἀνάγκη").includes("\u014Bk"));
  assert.ok(phonemizeGreek("σφίγξ").includes("\u014Bks"));
  assert.ok(phonemizeGreek("ἔγχος").includes("\u014Bx"));

  // Sigma voiced before β/γ/δ/μ
  assert.equal(phonemizeGreek("κόσμος"), "k\u02C8ozmos");

  // No Modern Greek iotacism: η -> eː, υ -> u, οι -> oi
  assert.equal(phonemizeGreek("ζωὴν"), "dzo\u02D0\u02C8e\u02D0n");
  assert.equal(phonemizeGreek("κύριος"), "k\u02C8urios");

  // Punctuation normalization
  assert.equal(phonemizeGreek("κυρίῳ\u00B7 τίς\u037E"), "kur\u02C8io\u02D0, t\u02C8is?");

  // Canonical John 3:16
  const john316 =
    "Οὕτως γὰρ ἠγάπησεν ὁ θεὸς τὸν κόσμον, ὥστε τὸν υἱὸν τὸν μονογενῆ ἔδωκεν, " +
    "ἵνα πᾶς ὁ πιστεύων εἰς αὐτὸν μὴ ἀπόληται ἀλλ\u02BC ἔχῃ ζωὴν αἰώνιον.";
  const prepared = prepareTtsInput(john316, "greek");
  assert.equal(prepared.lang, "greek");
  assert.equal(prepared.empty, false);
  assert.equal(prepared.ipa.includes("g"), false);
  assert.ok(prepared.ipa.includes(IPA_G));
});

test("Hebrew phonemizer handles Genesis 1:1 with niqqud & te'amim cleanly", () => {
  const gen1 =
    "בְּרֵאשִׁ֖ית בָּרָ֣א אֱלֹהִ֑ים אֵ֥ת הַשָּׁמַ֖יִם וְאֵ֥ת הָאָֽרֶץ׃";
  const out = phonemizeHebrew(gen1);
  assert.equal(
    out,
    "b\u0259\u0281e\u0283it ba\u0281a \u025Blohim et ha\u0283amajim v\u0259et haa\u0281\u025Bts."
  );
  assert.equal(out.toLowerCase().includes("hebrew"), false);
  assert.equal(out.includes("g"), false);

  // Begadkefat, shin/sin, shuruq, holam male, furtive patah, silent final he, gimel -> ɡ
  assert.equal(phonemizeHebrew("שָׁלוֹם"), "\u0283alom");
  assert.equal(phonemizeHebrew("יִשְׂרָאֵל"), "jis\u0281ael");
  assert.equal(phonemizeHebrew("רוּחַ"), "\u0281uax");
  assert.equal(phonemizeHebrew("גָּדוֹל"), IPA_G + "adol");
  assert.equal(phonemizeHebrew("תּוֹרָה"), "to\u0281a");
  assert.equal(phonemizeHebrew("בְּכָל\u05BEלְבָבְךָ֥"), "b\u0259xal l\u0259vavxa");

  // Cantillation-only input becomes empty
  assert.equal(prepareTtsInput("\u0591\u0596\u05BD\u05C0", "hebrew").empty, true);
});

test("Latin phonemizer implements Ecclesiastical IPA rules and uses IPA ɡ", () => {
  // Monophthongs and diaeresis blocking
  assert.equal(phonemizeLatin("caelum"), "t\u0283elum");
  assert.equal(phonemizeLatin("cælis"), "t\u0283elis");
  assert.equal(phonemizeLatin("cœli"), "t\u0283eli");
  assert.equal(phonemizeLatin("Israël"), "israel");
  assert.equal(phonemizeLatin("Míchaël"), "m\u02C8ikael");

  // Macrons stripped, acute stress -> ˈ
  assert.equal(
    phonemizeLatin("In prīncipiō creāvit Deus caelum."),
    "in print\u0283ipio kreavit deus t\u0283elum."
  );
  assert.equal(phonemizeLatin("regína"), "red\u0292\u02C8ina");

  // Palatals & clusters
  assert.equal(phonemizeLatin("ecce"), "ett\u0283e");
  assert.equal(phonemizeLatin("descéndit"), "de\u0283\u02C8endit");
  assert.equal(phonemizeLatin("Agnus"), "a\u0272us");
  assert.equal(phonemizeLatin("excélsis"), "ek\u0283\u02C8elsis");

  // ti + vowel -> tsi except after s/t/x and totius
  assert.equal(phonemizeLatin("grátia"), IPA_G + "r\u02C8atsia");
  assert.equal(phonemizeLatin("óstium"), "\u02C8ostium");
  assert.equal(phonemizeLatin("quæstióne"), "kwesti\u02C8one");
  assert.equal(phonemizeLatin("totíus"), "tot\u02C8ius");
  assert.equal(phonemizeLatin("totius"), "totius");

  // Exceptions & Greek loans & silent h
  assert.equal(phonemizeLatin("mihi"), "miki");
  assert.equal(phonemizeLatin("nihilóminus"), "nikil\u02C8ominus");
  assert.equal(phonemizeLatin("Christus"), "kristus");
  assert.equal(phonemizeLatin("prophéta"), "prof\u02C8eta");
  assert.equal(phonemizeLatin("thrónus"), "tr\u02C8onus");
  assert.equal(phonemizeLatin("homo"), "omo");

  // Hard g must be IPA ɡ (U+0261), never ASCII g
  const gloria = phonemizeLatin("glória ego");
  assert.ok(gloria.includes(IPA_G));
  assert.equal(gloria.includes("g"), false);
});

test("splitSentences splits multi-sentence IPA cleanly", () => {
  const chunks = splitSentences("in print\u0283ipio. erat verbum? amen!");
  assert.deepEqual(chunks, ["in print\u0283ipio.", "erat verbum?", "amen!"]);
  assert.deepEqual(splitSentences("   "), []);
});

test("resolveLang uses own-property lookup safely", () => {
  assert.equal(resolveLang("la"), "latin");
  assert.equal(resolveLang("grc"), "greek");
  assert.equal(resolveLang("he"), "hebrew");
  assert.equal(resolveLang("toString"), "latin");
  assert.equal(resolveLang("constructor"), "latin");
  assert.equal(resolveLang("__proto__"), "latin");
});

test("tokenizeTtsChunks preserves exact word span offsets across Latin, Greek, and Hebrew", () => {
  const cases = [
    {
      lang: "latin",
      text: "  In princípio erat Verbum, et Verbum erat apud Deum. Ómnia per ipsum facta sunt.",
      minChunks: 2,
    },
    {
      lang: "greek",
      text: "  Ἐν ἀρχῇ ἦν ὁ λόγος, καὶ ὁ λόγος ἦν πρὸς τὸν θεόν. Οὗτος ἦν ἐν ἀρχῇ.",
      minChunks: 2,
    },
    {
      lang: "hebrew",
      text:
        "  בְּרֵאשִׁ֖ית בָּרָ֣א אֱלֹהִ֑ים אֵ֥ת הַשָּׁמַ֖יִם וְאֵ֥ת הָאָֽרֶץ׃ " +
        "שְׁמַ֖ע יִשְׂרָאֵ֑ל יְהוָ֥ה ׀ אֶחָֽד׃ בְּכָל־לְבָבְךָ֥",
      minChunks: 2,
    },
  ];

  for (const tc of cases) {
    const res = tokenizeTtsChunks(tc.text, tc.lang);
    assert.equal(res.empty, false);
    assert.ok(res.chunks.length >= tc.minChunks, `${tc.lang}: expected >= ${tc.minChunks} chunks`);
    assert.ok(res.words.length > 0, `${tc.lang}: expected non-empty words`);

    let prevEnd = 0;
    for (const w of res.words) {
      assert.ok(w.start >= prevEnd, `${tc.lang}: overlapping word span`);
      assert.ok(w.end > w.start, `${tc.lang}: empty word span`);
      assert.equal(
        tc.text.slice(w.start, w.end),
        w.text,
        `${tc.lang}: span slice mismatch for ${w.text}`
      );
      assert.equal(/\s/.test(w.text), false, `${tc.lang}: word contains whitespace`);
      assert.ok(w.weight >= 1, `${tc.lang}: weight must be >= 1`);
      prevEnd = w.end;
    }

    const flattened = res.chunks.flatMap((c) => c.words);
    assert.equal(flattened.length, res.words.length);
  }
});

test("distributeChunkTimings produces monotonic non-overlapping timings summing to total duration", () => {
  const sample = "In princípio erat Verbum. Et Deus erat Verbum.";
  const res = tokenizeTtsChunks(sample, "latin");
  assert.equal(res.chunks.length, 2);

  const durations = [1.8, 1.4];
  const silenceSec = 0.18;
  const timings = distributeChunkTimings(res.chunks, durations, silenceSec);

  assert.equal(timings.length, res.words.length);
  for (let i = 0; i < timings.length; i++) {
    assert.ok(timings[i].startSec >= 0);
    assert.ok(timings[i].endSec > timings[i].startSec);
    if (i > 0) {
      assert.ok(
        timings[i].startSec >= timings[i - 1].endSec - 1e-12,
        `Timing ${i} overlaps previous`
      );
    }
  }

  const expectedTotal = durations[0] + silenceSec + durations[1];
  assert.ok(Math.abs(timings[timings.length - 1].endSec - expectedTotal) < 1e-9);
});

test("100% phoneme_id_map coverage across all 3 vendored voice configs", () => {
  const corpora = {
    latin:
      "In princípio erat Verbum, et Verbum erat apud Deum, et Deus erat Verbum. " +
      "Glória in excélsis Deo, Agnus Dei, grátia, óstium, mihi, nihil, Israël, Christus, prophéta, thrónus, ecce, regína.",
    greek:
      "Οὕτως γὰρ ἠγάπησεν ὁ θεὸς τὸν κόσμον, ὥστε τὸν υἱὸν τὸν μονογενῆ ἔδωκεν, " +
      "ἵνα πᾶς ὁ πιστεύων εἰς αὐτὸν μὴ ἀπόληται ἀλλ\u02BC ἔχῃ ζωὴν αἰώνιον. ἄγγελος, ἀνάγκη, σφίγξ, ἔγχος, ῥῆμα, ἀΐδιος.",
    hebrew:
      "בְּרֵאשִׁ֖ית בָּרָ֣א אֱלֹהִ֑ים אֵ֥ת הַשָּׁמַ֖יִם וְאֵ֥ת הָאָֽרֶץ׃ " +
      "שְׁמַ֖ע יִשְׂרָאֵ֑ל יְהוָ֥ה אֱלֹהֵ֖ינוּ יְהוָ֥ה אֶחָֽד׃ גָּדוֹל רוּחַ שָׁלוֹם תּוֹרָה.",
  };

  for (const [lang, sample] of Object.entries(corpora)) {
    const configPath = path.join(VENDOR_DIR, "voices", lang, "model.onnx.json");
    assert.ok(fs.existsSync(configPath), `Missing vendored config: ${configPath}`);
    const config = JSON.parse(fs.readFileSync(configPath, "utf-8"));
    const map = config.phoneme_id_map;

    const prepared = prepareTtsInput(sample, lang);
    assert.equal(prepared.empty, false);
    assert.equal(prepared.ipa.includes("g"), false, `${lang} emitted ASCII 'g'`);

    const missing = new Set();
    for (const ch of prepared.ipa) {
      if (!(ch in map)) {
        missing.add(`${ch} (U+${ch.codePointAt(0).toString(16).toUpperCase().padStart(4, "0")})`);
      }
    }
    assert.deepEqual(
      [...missing],
      [],
      `${lang} emitted IPA symbols missing from phoneme_id_map: ${[...missing].join(", ")}`
    );

    const ids = ipaToPhonemeIds(prepared.ipa, map);
    assert.equal(ids[0], map["^"][0]);
    assert.equal(ids[ids.length - 1], map["$"][0]);
    assert.ok(ids.length > 20);
  }
});

test("E2E ONNX Runtime Web synthesis across all 3 vendored voices (0.5x, 0.75x, 1x, 1.5x)", async () => {
  const ortModulePath = path.join(VENDOR_DIR, "ort", "ort.wasm.min.mjs");
  assert.ok(fs.existsSync(ortModulePath), `Missing vendored ORT module: ${ortModulePath}`);

  const ort = await import(pathToFileURL(ortModulePath).href);
  ort.env.wasm.numThreads = 1;
  ort.env.wasm.wasmPaths = pathToFileURL(path.join(VENDOR_DIR, "ort") + path.sep).href;

  const samples = {
    latin:
      "Sic enim Deus diléxit mundum, ut Fílium suum unigénitum daret: " +
      "ut omnis qui credit in eum, non péreat, sed hábeat vitam ætérnam.",
    greek:
      "Οὕτως γὰρ ἠγάπησεν ὁ θεὸς τὸν κόσμον, ὥστε τὸν υἱὸν τὸν μονογενῆ ἔδωκεν, " +
      "ἵνα πᾶς ὁ πιστεύων εἰς αὐτὸν μὴ ἀπόληται ἀλλ\u02BC ἔχῃ ζωὴν αἰώνιον.",
    hebrew: "בְּרֵאשִׁ֖ית בָּרָ֣א אֱלֹהִ֑ים אֵ֥ת הַשָּׁמַ֖יִם וְאֵ֥ת הָאָֽרֶץ׃",
  };
  const minNormalDurationSec = { latin: 4.5, greek: 6.0, hebrew: 1.5 };
  const speedStops = [
    { label: "0.5x", lengthScale: 2.0 },
    { label: "0.75x", lengthScale: 1.333 },
    { label: "1x", lengthScale: 1.0 },
    { label: "1.5x", lengthScale: 0.667 },
  ];

  for (const [lang, text] of Object.entries(samples)) {
    const modelPath = path.join(VENDOR_DIR, "voices", lang, "model.onnx");
    const configPath = path.join(VENDOR_DIR, "voices", lang, "model.onnx.json");
    assert.ok(fs.existsSync(modelPath), `Missing vendored model: ${modelPath}`);

    const config = JSON.parse(fs.readFileSync(configPath, "utf-8"));
    const modelBytes = fs.readFileSync(modelPath);
    const session = await ort.InferenceSession.create(modelBytes, {
      executionProviders: ["wasm"],
    });

    try {
      const prepared = prepareTtsInput(text, lang);
      const ids = ipaToPhonemeIds(prepared.ipa, config.phoneme_id_map);
      const inputTensor = new ort.Tensor(
        "int64",
        BigInt64Array.from(ids, (v) => BigInt(v)),
        [1, ids.length]
      );
      const lengthsTensor = new ort.Tensor(
        "int64",
        BigInt64Array.from([BigInt(ids.length)]),
        [1]
      );

      const noiseScale = config.inference?.noise_scale ?? 0.667;
      const noiseW = config.inference?.noise_w ?? 0.8;
      const sampleRate = config.audio?.sample_rate ?? 22050;

      const durationsByStop = {};
      for (const { label, lengthScale } of speedStops) {
        const scalesTensor = new ort.Tensor(
          "float32",
          new Float32Array([noiseScale, lengthScale, noiseW]),
          [3]
        );
        const results = await session.run({
          input: inputTensor,
          input_lengths: lengthsTensor,
          scales: scalesTensor,
        });
        const output = results.output || Object.values(results)[0];
        const pcm = output.data;

        assert.ok(
          pcm.length > 10000,
          `${lang} (${label}, scale=${lengthScale}) PCM too short: ${pcm.length}`
        );

        let peak = 0;
        let sumSq = 0;
        for (let i = 0; i < pcm.length; i++) {
          const v = pcm[i];
          const abs = Math.abs(v);
          if (abs > peak) {
            peak = abs;
          }
          sumSq += v * v;
        }
        const rms = Math.sqrt(sumSq / pcm.length);

        assert.ok(peak > 0.05, `${lang} (${label}) peak too low: ${peak}`);
        assert.ok(rms > 0.01, `${lang} (${label}) RMS too low: ${rms}`);

        const durationSec = pcm.length / sampleRate;
        if (label === "1x") {
          assert.ok(
            durationSec >= minNormalDurationSec[lang],
            `${lang} (1x) duration ${durationSec.toFixed(2)}s below minimum ${minNormalDurationSec[lang]}s`
          );
        }
        const timings = distributeChunkTimings(prepared.chunks, [durationSec], 0.18);
        assert.equal(timings.length, prepared.words.length);
        assert.ok(
          Math.abs(timings[timings.length - 1].endSec - durationSec) < 1e-9,
          `${lang} (${label}) timings should end at synthesized duration`
        );

        durationsByStop[label] = durationSec;
      }

      assert.ok(
        durationsByStop["0.5x"] > durationsByStop["0.75x"] &&
          durationsByStop["0.75x"] > durationsByStop["1x"] &&
          durationsByStop["1x"] > durationsByStop["1.5x"],
        `${lang} duration ordering failed: ` +
          `0.5x=${durationsByStop["0.5x"].toFixed(2)}s, ` +
          `0.75x=${durationsByStop["0.75x"].toFixed(2)}s, ` +
          `1x=${durationsByStop["1x"].toFixed(2)}s, ` +
          `1.5x=${durationsByStop["1.5x"].toFixed(2)}s`
      );
    } finally {
      await session.release();
    }
  }
});
