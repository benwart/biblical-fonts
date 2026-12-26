import ESpeakNG from "../assets/vendor/espeak-ng/espeak-ng.js";

const ALLOWED_VOICES = new Set(["grc", "he", "it"]);
const WASM_URL = new URL("../assets/vendor/espeak-ng/espeak-ng.wasm", import.meta.url);
const encoder = new TextEncoder();

let wasmModulePromise = null;

async function getWasmModule() {
  if (!wasmModulePromise) {
    wasmModulePromise = (async () => {
      const response = await fetch(WASM_URL);
      if (!response.ok) {
        throw new Error("Failed to load voice engine (" + response.status + ")");
      }
      if (typeof WebAssembly.compileStreaming === "function") {
        try {
          return await WebAssembly.compileStreaming(response.clone());
        } catch (_err) {
          // Fallback when server serves .wasm without application/wasm MIME type
        }
      }
      const bytes = await response.arrayBuffer();
      return WebAssembly.compile(bytes);
    })().catch((err) => {
      wasmModulePromise = null;
      throw err;
    });
  }
  return wasmModulePromise;
}

function clampWpm(wpm) {
  const num = Number(wpm);
  if (!Number.isFinite(num)) {
    return 145;
  }
  return Math.max(80, Math.min(260, Math.round(num)));
}

async function synthesize(text, voice, wpm) {
  if (!ALLOWED_VOICES.has(voice)) {
    throw new Error("Unsupported voice: " + String(voice));
  }
  if (typeof text !== "string" || !text.trim()) {
    throw new Error("Empty text");
  }

  const wasmModule = await getWasmModule();
  const safeWpm = String(clampWpm(wpm));
  const inputBytes = encoder.encode(text);

  const stderrLines = [];
  const mod = await ESpeakNG({
    instantiateWasm(imports, receiveInstance) {
      WebAssembly.instantiate(wasmModule, imports).then(
        (instance) => receiveInstance(instance, wasmModule),
        (err) => {
          throw err;
        }
      );
      return {};
    },
    arguments: ["-f", "/input.txt", "-v", voice, "-s", safeWpm, "-w", "/out.wav"],
    preRun: [
      (m) => {
        m.FS.writeFile("/input.txt", inputBytes);
      },
    ],
    print: () => {},
    printErr: (line) => {
      if (line) {
        stderrLines.push(String(line));
      }
    },
  });

  let wavView;
  try {
    wavView = mod.FS.readFile("/out.wav");
  } finally {
    try {
      mod.FS.unlink("/input.txt");
    } catch (_err) {
      // Ignore cleanup errors
    }
    try {
      mod.FS.unlink("/out.wav");
    } catch (_err) {
      // Ignore cleanup errors
    }
  }

  if (!wavView || wavView.byteLength <= 44) {
    const detail = stderrLines.length ? ": " + stderrLines.join(" ") : "";
    throw new Error("Voice synthesis produced no audio" + detail);
  }

  // Copy into a standalone ArrayBuffer so Emscripten heap memory is never transferred
  return wavView.slice().buffer;
}

self.addEventListener("message", async (event) => {
  const data = event.data || {};
  const id = data.id;
  try {
    const wavBuffer = await synthesize(data.text, data.voice, data.wpm);
    self.postMessage({ id: id, ok: true, wav: wavBuffer }, [wavBuffer]);
  } catch (err) {
    self.postMessage({
      id: id,
      ok: false,
      error: err instanceof Error ? err.message : String(err),
    });
  }
});
