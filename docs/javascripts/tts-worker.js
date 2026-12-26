import * as ort from "../assets/vendor/neural-tts/ort/ort.wasm.min.mjs";

const CACHE_NAME = "lectio-neural-tts-v1";
const ALLOWED_LANGS = new Set(["latin", "greek", "hebrew"]);
const PROGRESS_THROTTLE_MS = 60;
const SILENCE_MS = 180;
const TAIL_SILENCE_MS = 100;

const VOICE_LABELS = Object.freeze({
  latin: "Ecclesiastical Latin (Paola)",
  greek: "Biblical Greek (Rapunzelina)",
  hebrew: "Biblical Hebrew (Thorsten)",
});

const VOICE_APPROX_BYTES = 63221984;

const ORT_BASE_URL = new URL("../assets/vendor/neural-tts/ort/", import.meta.url).href;
ort.env.wasm.numThreads = 1;
ort.env.wasm.wasmPaths = ORT_BASE_URL;

// Keep at most 1 active InferenceSession in memory to prevent mobile OOM;
// Cache API makes switching back fast with 0 network.
let activeLang = null;
let activeSession = null;
let activeConfig = null;
let loadChain = Promise.resolve();

const activeAbortControllers = new Map();

function voiceAssetUrl(lang, filename) {
  return new URL(
    "../assets/vendor/neural-tts/voices/" + lang + "/" + filename,
    import.meta.url
  ).href;
}

async function openCacheSafe() {
  if (typeof caches === "undefined" || !caches || typeof caches.open !== "function") {
    return null;
  }
  try {
    return await caches.open(CACHE_NAME);
  } catch (_err) {
    return null;
  }
}

function createAbortError() {
  const err = new Error("Download cancelled");
  err.name = "AbortError";
  return err;
}

async function fetchWithProgress(url, opts) {
  const id = opts.id;
  const phase = opts.phase;
  const label = opts.label;
  const signal = opts.signal;
  const fallbackTotalBytes = opts.fallbackTotalBytes || 0;
  const reportProgress = Boolean(opts.reportProgress);
  const contentType = opts.contentType || "application/octet-stream";

  if (signal && signal.aborted) {
    throw createAbortError();
  }

  const cache = await openCacheSafe();
  if (cache) {
    try {
      const cached = await cache.match(url);
      if (cached && cached.ok) {
        return await cached.arrayBuffer();
      }
    } catch (_err) {
      // Fall through to network fetch
    }
  }

  const response = await fetch(url, { signal: signal });
  if (!response.ok) {
    throw new Error("Failed to fetch voice asset (" + response.status + ")");
  }

  const contentLengthHeader = response.headers.get("Content-Length");
  const parsedLength = contentLengthHeader ? Number(contentLengthHeader) : 0;
  const totalBytes =
    Number.isFinite(parsedLength) && parsedLength > 0
      ? parsedLength
      : fallbackTotalBytes;

  if (reportProgress) {
    self.postMessage({
      type: "download-start",
      id: id,
      phase: phase,
      label: label,
      totalBytes: totalBytes,
    });
  }

  let bytes;
  if (response.body && typeof response.body.getReader === "function") {
    const reader = response.body.getReader();
    const chunks = [];
    let loadedBytes = 0;
    let lastReportTime = 0;

    try {
      while (true) {
        if (signal && signal.aborted) {
          try {
            await reader.cancel();
          } catch (_err) {
            // Ignore cancel errors
          }
          throw createAbortError();
        }
        const result = await reader.read();
        if (result.done) {
          break;
        }
        const chunk = result.value;
        chunks.push(chunk);
        loadedBytes += chunk.byteLength;

        if (reportProgress) {
          const now = Date.now();
          if (now - lastReportTime >= PROGRESS_THROTTLE_MS) {
            lastReportTime = now;
            self.postMessage({
              type: "download-progress",
              id: id,
              phase: phase,
              label: label,
              loadedBytes: loadedBytes,
              totalBytes: totalBytes > 0 ? totalBytes : loadedBytes,
            });
          }
        }
      }
    } catch (err) {
      if (signal && signal.aborted) {
        throw createAbortError();
      }
      throw err;
    }

    const merged = new Uint8Array(loadedBytes);
    let offset = 0;
    for (const chunk of chunks) {
      merged.set(chunk, offset);
      offset += chunk.byteLength;
    }
    bytes = merged.buffer;

    if (reportProgress) {
      self.postMessage({
        type: "download-progress",
        id: id,
        phase: phase,
        label: label,
        loadedBytes: loadedBytes,
        totalBytes: totalBytes > 0 ? totalBytes : loadedBytes,
      });
    }
  } else {
    bytes = await response.arrayBuffer();
    if (signal && signal.aborted) {
      throw createAbortError();
    }
    if (reportProgress) {
      self.postMessage({
        type: "download-progress",
        id: id,
        phase: phase,
        label: label,
        loadedBytes: bytes.byteLength,
        totalBytes: totalBytes > 0 ? totalBytes : bytes.byteLength,
      });
    }
  }

  if (cache && !(signal && signal.aborted)) {
    try {
      await cache.put(
        url,
        new Response(bytes.slice(0), {
          headers: { "Content-Type": contentType },
        })
      );
    } catch (_err) {
      // Ignore Cache API quota or storage errors
    }
  }

  return bytes;
}

async function ensureVoiceSession(lang, id, signal) {
  if (activeLang === lang && activeSession && activeConfig) {
    return { session: activeSession, config: activeConfig };
  }

  const label = VOICE_LABELS[lang] || lang;
  const configUrl = voiceAssetUrl(lang, "model.onnx.json");
  const modelUrl = voiceAssetUrl(lang, "model.onnx");

  const configBuf = await fetchWithProgress(configUrl, {
    id: id,
    phase: "config",
    label: label,
    signal: signal,
    fallbackTotalBytes: 6500,
    reportProgress: false,
    contentType: "application/json",
  });

  if (signal && signal.aborted) {
    throw createAbortError();
  }

  const configText = new TextDecoder("utf-8").decode(configBuf);
  const config = JSON.parse(configText);

  const modelBuf = await fetchWithProgress(modelUrl, {
    id: id,
    phase: "model",
    label: label,
    signal: signal,
    fallbackTotalBytes: VOICE_APPROX_BYTES,
    reportProgress: true,
    contentType: "application/octet-stream",
  });

  if (signal && signal.aborted) {
    throw createAbortError();
  }

  if (activeSession) {
    const prev = activeSession;
    activeSession = null;
    activeConfig = null;
    activeLang = null;
    try {
      await prev.release();
    } catch (_err) {
      // Ignore release errors
    }
  }

  self.postMessage({
    type: "synthesizing",
    id: id,
    lang: lang,
  });

  const session = await ort.InferenceSession.create(new Uint8Array(modelBuf), {
    executionProviders: ["wasm"],
  });

  if (signal && signal.aborted) {
    try {
      await session.release();
    } catch (_err) {
      // Ignore release errors
    }
    throw createAbortError();
  }

  activeLang = lang;
  activeSession = session;
  activeConfig = config;
  return { session: session, config: config };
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

function clampPcm(samples) {
  const out = new Float32Array(samples.length);
  for (let i = 0; i < samples.length; i++) {
    const v = samples[i];
    out[i] = v > 1 ? 1 : v < -1 ? -1 : v;
  }
  return out;
}

function concatPcmChunks(chunks, sampleRate) {
  const silenceSamples = Math.round((sampleRate * SILENCE_MS) / 1000);
  const tailSamples = Math.round((sampleRate * TAIL_SILENCE_MS) / 1000);
  let totalLength = tailSamples;
  for (let i = 0; i < chunks.length; i++) {
    totalLength += chunks[i].length;
    if (i < chunks.length - 1) {
      totalLength += silenceSamples;
    }
  }
  const combined = new Float32Array(totalLength);
  let offset = 0;
  for (let i = 0; i < chunks.length; i++) {
    combined.set(chunks[i], offset);
    offset += chunks[i].length;
    if (i < chunks.length - 1) {
      offset += silenceSamples;
    }
  }
  return combined;
}

function distributeChunkTimings(chunkEntries, sampleRate) {
  const silenceSamples = Math.round((sampleRate * SILENCE_MS) / 1000);
  const silenceSec = silenceSamples / sampleRate;
  const timings = [];
  let offsetSec = 0;

  for (let c = 0; c < chunkEntries.length; c++) {
    const entry = chunkEntries[c];
    const durationSec = entry.pcm.length / sampleRate;
    const words = Array.isArray(entry.words) ? entry.words : [];

    if (words.length > 0 && durationSec > 0) {
      let totalWeight = 0;
      for (let i = 0; i < words.length; i++) {
        const w = Number(words[i].weight);
        totalWeight += Number.isFinite(w) && w > 0 ? w : 1;
      }

      let cursor = offsetSec;
      let cumWeight = 0;
      for (let i = 0; i < words.length; i++) {
        const word = words[i];
        const w = Number(word.weight);
        cumWeight += Number.isFinite(w) && w > 0 ? w : 1;
        const isLast = i === words.length - 1;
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
    if (c < chunkEntries.length - 1) {
      offsetSec += silenceSec;
    }
  }

  return timings;
}

async function synthesize(id, lang, chunks, lengthScale, signal) {
  if (!ALLOWED_LANGS.has(lang)) {
    throw new Error("Unsupported language: " + String(lang));
  }
  if (!Array.isArray(chunks) || chunks.length === 0) {
    throw new Error("Empty text");
  }

  const { session, config } = await ensureVoiceSession(lang, id, signal);
  if (signal && signal.aborted) {
    throw createAbortError();
  }

  self.postMessage({
    type: "synthesizing",
    id: id,
    lang: lang,
  });

  const inference = config.inference || {};
  const noiseScale =
    typeof inference.noise_scale === "number" ? inference.noise_scale : 0.667;
  const noiseW = typeof inference.noise_w === "number" ? inference.noise_w : 0.8;
  const safeLengthScale =
    typeof lengthScale === "number" && Number.isFinite(lengthScale) && lengthScale > 0
      ? lengthScale
      : 1.0;
  const sampleRate =
    config.audio && typeof config.audio.sample_rate === "number"
      ? config.audio.sample_rate
      : 22050;

  const scalesTensor = new ort.Tensor(
    "float32",
    new Float32Array([noiseScale, safeLengthScale, noiseW]),
    [3]
  );

  const synthesizedChunks = [];
  for (const chunk of chunks) {
    if (signal && signal.aborted) {
      throw createAbortError();
    }
    const chunkIpa = typeof chunk === "string" ? chunk : chunk && chunk.ipa;
    const chunkWords =
      chunk && typeof chunk === "object" && Array.isArray(chunk.words)
        ? chunk.words
        : [];
    const phonemeIds = ipaToPhonemeIds(chunkIpa, config.phoneme_id_map);
    if (phonemeIds.length <= 2) {
      continue;
    }
    const inputData = BigInt64Array.from(phonemeIds, (v) => BigInt(v));
    const inputTensor = new ort.Tensor("int64", inputData, [1, phonemeIds.length]);
    const lengthsTensor = new ort.Tensor(
      "int64",
      BigInt64Array.from([BigInt(phonemeIds.length)]),
      [1]
    );

    const results = await session.run({
      input: inputTensor,
      input_lengths: lengthsTensor,
      scales: scalesTensor,
    });

    const outputTensor = results.output || Object.values(results)[0];
    if (!outputTensor || !outputTensor.data || outputTensor.data.length === 0) {
      continue;
    }
    synthesizedChunks.push({
      pcm: clampPcm(outputTensor.data),
      words: chunkWords,
    });
  }

  if (synthesizedChunks.length === 0) {
    throw new Error("Voice synthesis produced no audio");
  }

  const pcm = concatPcmChunks(
    synthesizedChunks.map((entry) => entry.pcm),
    sampleRate
  );
  const timings = distributeChunkTimings(synthesizedChunks, sampleRate);
  return { pcm: pcm, sampleRate: sampleRate, timings: timings };
}

self.addEventListener("message", (event) => {
  const data = event.data || {};

  if (data.type === "cancel") {
    const controller = activeAbortControllers.get(data.id);
    if (controller) {
      controller.abort();
      activeAbortControllers.delete(data.id);
    }
    return;
  }

  if (data.type !== "synthesize") {
    return;
  }

  const id = data.id;
  const controller = new AbortController();
  activeAbortControllers.set(id, controller);

  loadChain = loadChain
    .then(async () => {
      try {
        const result = await synthesize(
          id,
          data.lang,
          data.chunks,
          data.lengthScale,
          controller.signal
        );
        self.postMessage(
          {
            type: "result",
            id: id,
            ok: true,
            pcm: result.pcm.buffer,
            sampleRate: result.sampleRate,
            timings: result.timings,
          },
          [result.pcm.buffer]
        );
      } catch (err) {
        const cancelled = Boolean(
          (err && err.name === "AbortError") || controller.signal.aborted
        );
        self.postMessage({
          type: "result",
          id: id,
          ok: false,
          cancelled: cancelled,
          error: err instanceof Error ? err.message : String(err),
        });
      } finally {
        activeAbortControllers.delete(id);
      }
    })
    .catch(() => {
      activeAbortControllers.delete(id);
    });
});
