#!/usr/bin/env node
/**
 * Synthesize Lectio legend and biblical phrase WAV clips using vendored
 * ONNX Runtime Web + Piper VITS neural voices (latin, greek, hebrew, english).
 *
 * Usage:
 *   node scripts/synthesize_neural_clips.mjs <manifest.json> <output_dir>
 */

import fs from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const require = createRequire(import.meta.url);
const __dirname = path.dirname(fileURLToPath(import.meta.url));
const REPO_ROOT = path.resolve(__dirname, "..");

const { prepareTtsInput, ipaToPhonemeIds } = require(
  path.join(REPO_ROOT, "docs", "javascripts", "tts-phonemizer.js")
);

const SAMPLE_RATE = 22050;
const PAUSE_MS = 260;
const PHRASE_SENTENCE_PAUSE_MS = 180;
const LEAD_PAD_MS = 60;
const TAIL_PAD_MS = 160;
const FADE_MS = 10;
const TARGET_RMS = 0.14;
const MAX_PEAK = 0.90;
const TRIM_THRESHOLD = 0.002;
const TRIM_MARGIN_MS = 60;

function computeMetrics(pcm) {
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
  const rms = pcm.length > 0 ? Math.sqrt(sumSq / pcm.length) : 0;
  return { peak, rms };
}

function trimSilence(pcm, sampleRate) {
  const margin = Math.round((TRIM_MARGIN_MS / 1000) * sampleRate);
  let start = 0;
  while (start < pcm.length && Math.abs(pcm[start]) < TRIM_THRESHOLD) {
    start++;
  }
  let end = pcm.length - 1;
  while (end > start && Math.abs(pcm[end]) < TRIM_THRESHOLD) {
    end--;
  }
  if (start >= end) {
    return pcm;
  }
  const s = Math.max(0, start - margin);
  const e = Math.min(pcm.length, end + 1 + margin);
  return pcm.subarray(s, e);
}

function normalizeAndFade(pcm, sampleRate) {
  const trimmed = trimSilence(pcm, sampleRate);
  const { peak, rms } = computeMetrics(trimmed);
  const out = new Float32Array(trimmed.length);

  let gain = 1.0;
  if (rms > 1e-6) {
    gain = TARGET_RMS / rms;
    if (peak * gain > MAX_PEAK) {
      gain = MAX_PEAK / peak;
    }
  }

  for (let i = 0; i < trimmed.length; i++) {
    let v = trimmed[i] * gain;
    if (v > 1.0) v = 1.0;
    else if (v < -1.0) v = -1.0;
    out[i] = v;
  }

  const fadeSamples = Math.min(
    Math.round((FADE_MS / 1000) * sampleRate),
    Math.floor(out.length / 4)
  );
  for (let i = 0; i < fadeSamples; i++) {
    const ramp = i / fadeSamples;
    out[i] *= ramp;
    out[out.length - 1 - i] *= ramp;
  }

  return out;
}

function concatSegments(segments, pauseSamples) {
  let total = 0;
  for (let i = 0; i < segments.length; i++) {
    total += segments[i].length;
    if (i + 1 < segments.length) {
      total += pauseSamples;
    }
  }
  const merged = new Float32Array(total);
  let offset = 0;
  for (let i = 0; i < segments.length; i++) {
    merged.set(segments[i], offset);
    offset += segments[i].length;
    if (i + 1 < segments.length) {
      offset += pauseSamples;
    }
  }
  return merged;
}

function padSilence(pcm, leadSamples, tailSamples) {
  const padded = new Float32Array(leadSamples + pcm.length + tailSamples);
  padded.set(pcm, leadSamples);
  return padded;
}

function readWavF32Mono(wavPath) {
  const buf = fs.readFileSync(wavPath);
  let pos = 12;
  while (pos + 8 <= buf.length) {
    const id = buf.toString("ascii", pos, pos + 4);
    const size = buf.readUInt32LE(pos + 4);
    if (id === "data") {
      const start = pos + 8;
      const count = Math.floor(size / 4);
      const pcm = new Float32Array(count);
      for (let i = 0; i < count; i++) {
        pcm[i] = buf.readFloatLE(start + i * 4);
      }
      return pcm;
    }
    pos += 8 + size + (size & 1);
  }
  throw new Error(`Missing WAV data chunk in ${wavPath}`);
}

function encodeWav16Mono(pcm, sampleRate) {
  const dataBytes = pcm.length * 2;
  const buf = Buffer.alloc(44 + dataBytes);

  buf.write("RIFF", 0, "ascii");
  buf.writeUInt32LE(36 + dataBytes, 4);
  buf.write("WAVE", 8, "ascii");
  buf.write("fmt ", 12, "ascii");
  buf.writeUInt32LE(16, 16); // PCM fmt chunk size
  buf.writeUInt16LE(1, 20); // PCM format
  buf.writeUInt16LE(1, 22); // mono
  buf.writeUInt32LE(sampleRate, 24);
  buf.writeUInt32LE(sampleRate * 2, 28); // byte rate
  buf.writeUInt16LE(2, 32); // block align
  buf.writeUInt16LE(16, 34); // bits per sample
  buf.write("data", 36, "ascii");
  buf.writeUInt32LE(dataBytes, 40);

  for (let i = 0; i < pcm.length; i++) {
    const s = Math.max(-1, Math.min(1, pcm[i]));
    const int16 = s < 0 ? Math.round(s * 32768) : Math.round(s * 32767);
    buf.writeInt16LE(int16, 44 + i * 2);
  }
  return buf;
}

function assertIpaCovered(ipa, phonemeIdMap, label) {
  const missing = [];
  for (const ch of ipa) {
    if (!(ch in phonemeIdMap)) {
      missing.push(
        `${ch} (U+${ch.codePointAt(0).toString(16).toUpperCase().padStart(4, "0")})`
      );
    }
  }
  if (missing.length > 0) {
    throw new Error(
      `Missing IPA phoneme(s) for ${label}: ${missing.join(", ")}`
    );
  }
}

async function synthesizeIpa(ort, voice, ipa, lengthScale = 1.0, label = "") {
  assertIpaCovered(ipa, voice.config.phoneme_id_map, label || ipa);
  const ids = ipaToPhonemeIds(ipa, voice.config.phoneme_id_map);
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
  const noiseScale = voice.config.inference?.noise_scale ?? 0.5;
  const noiseW = voice.config.inference?.noise_w ?? 0.333;
  const scalesTensor = new ort.Tensor(
    "float32",
    new Float32Array([noiseScale, lengthScale, noiseW]),
    [3]
  );

  const results = await voice.session.run({
    input: inputTensor,
    input_lengths: lengthsTensor,
    scales: scalesTensor,
  });
  const output = results.output || Object.values(results)[0];
  return new Float32Array(output.data);
}

async function main() {
  const [, , manifestPath, outDir] = process.argv;
  if (!manifestPath || !outDir) {
    console.error(
      "Usage: node scripts/synthesize_neural_clips.mjs <manifest.json> <output_dir>"
    );
    process.exit(2);
  }

  const manifest = JSON.parse(fs.readFileSync(manifestPath, "utf-8"));
  const ortDir = manifest.ort_dir;
  const ortModulePath = path.join(ortDir, "ort.wasm.min.mjs");
  const ort = await import(pathToFileURL(ortModulePath).href);
  ort.env.wasm.numThreads = 1;
  ort.env.wasm.wasmPaths = pathToFileURL(ortDir + path.sep).href;

  fs.mkdirSync(outDir, { recursive: true });

  const voices = {};
  try {
    for (const [name, paths] of Object.entries(manifest.voices)) {
      const config = JSON.parse(fs.readFileSync(paths.config, "utf-8"));
      const sr = config.audio?.sample_rate ?? SAMPLE_RATE;
      if (sr !== SAMPLE_RATE) {
        throw new Error(`Unexpected sample rate ${sr} for voice ${name}`);
      }
      const modelBytes = fs.readFileSync(paths.model);
      const session = await ort.InferenceSession.create(modelBytes, {
        executionProviders: ["wasm"],
      });
      voices[name] = { config, session };
    }

    const pauseSamples = Math.round((PAUSE_MS / 1000) * SAMPLE_RATE);
    const phrasePauseSamples = Math.round(
      (PHRASE_SENTENCE_PAUSE_MS / 1000) * SAMPLE_RATE
    );
    const leadPadSamples = Math.round((LEAD_PAD_MS / 1000) * SAMPLE_RATE);
    const tailPadSamples = Math.round((TAIL_PAD_MS / 1000) * SAMPLE_RATE);
    const report = [];

    for (const clip of manifest.clips) {
      let finalPcm;
      let soundMetrics = null;
      let englishMetrics = null;
      let soundDurationSec = null;
      let englishDurationSec = null;

      if (clip.kind === "phrase") {
        const prepared = prepareTtsInput(clip.phrase_text, clip.sound_voice);
        if (prepared.empty) {
          throw new Error(`Empty IPA for phrase clip ${clip.clip_id}`);
        }
        const voice = voices[clip.sound_voice];
        const segs = [];
        for (const chunk of prepared.chunks) {
          const raw = await synthesizeIpa(
            ort,
            voice,
            chunk.ipa,
            clip.sound_length_scale ?? 1.15,
            `${clip.clip_id}:phrase`
          );
          segs.push(normalizeAndFade(raw, SAMPLE_RATE));
        }
        const merged = concatSegments(segs, phrasePauseSamples);
        soundDurationSec = merged.length / SAMPLE_RATE;
        finalPcm = padSilence(merged, leadPadSamples, tailPadSamples);
        soundMetrics = computeMetrics(merged);
      } else {
        const enVoice = voices.english;
        let normSound;
        if (clip.human_sound_wav) {
          normSound = readWavF32Mono(clip.human_sound_wav);
        } else {
          const langVoice = voices[clip.sound_voice];
          const rawSound = await synthesizeIpa(
            ort,
            langVoice,
            clip.sound_ipa,
            clip.sound_length_scale ?? 1.15,
            `${clip.clip_id}:sound`
          );
          normSound = normalizeAndFade(rawSound, SAMPLE_RATE);
        }
        const rawEnglish = await synthesizeIpa(
          ort,
          enVoice,
          clip.english_ipa,
          clip.english_length_scale ?? 1.12,
          `${clip.clip_id}:english`
        );
        const normEnglish = normalizeAndFade(rawEnglish, SAMPLE_RATE);
        soundDurationSec = normSound.length / SAMPLE_RATE;
        englishDurationSec = normEnglish.length / SAMPLE_RATE;
        soundMetrics = computeMetrics(normSound);
        englishMetrics = computeMetrics(normEnglish);

        const ordered =
          clip.order === "english_first"
            ? [normEnglish, normSound]
            : [normSound, normEnglish];
        finalPcm = padSilence(
          concatSegments(ordered, pauseSamples),
          leadPadSamples,
          tailPadSamples
        );
      }

      const wavPath = path.join(outDir, `${clip.clip_id}.wav`);
      fs.writeFileSync(wavPath, encodeWav16Mono(finalPcm, SAMPLE_RATE));

      const totalMetrics = computeMetrics(finalPcm);
      report.push({
        clip_id: clip.clip_id,
        kind: clip.kind,
        duration_sec: Number((finalPcm.length / SAMPLE_RATE).toFixed(3)),
        sound_duration_sec:
          soundDurationSec !== null ? Number(soundDurationSec.toFixed(3)) : null,
        english_duration_sec:
          englishDurationSec !== null
            ? Number(englishDurationSec.toFixed(3))
            : null,
        rms: Number(totalMetrics.rms.toFixed(4)),
        peak: Number(totalMetrics.peak.toFixed(4)),
        sound_rms: soundMetrics ? Number(soundMetrics.rms.toFixed(4)) : null,
        english_rms: englishMetrics
          ? Number(englishMetrics.rms.toFixed(4))
          : null,
      });
    }

    process.stdout.write(JSON.stringify(report) + "\n");
  } finally {
    for (const voice of Object.values(voices)) {
      await voice.session.release();
    }
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
