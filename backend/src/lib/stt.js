import { execFile } from "node:child_process";
import { mkdtemp, readFile, rm, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import path from "node:path";
import { promisify } from "node:util";
import ffmpegPath from "ffmpeg-static";
import { pipeline } from "@xenova/transformers";

const execFileAsync = promisify(execFile);

// Local, on-device speech-to-text (Whisper via ONNX) — same "no API key, nothing leaves the
// server" approach as the RAG embeddings in rag.js. whisper-small: real Korean transcription
// accuracy (tiny mangled "국민건강보험공단" into "국민건강볶음봉단" and dropped the RAG match
// below threshold in testing). ~250MB download on first request — if that's too slow for the
// demo box, whisper-base is a smaller fallback; whisper-medium if even more accuracy is needed.
let transcriberPromise;
function getTranscriber() {
  transcriberPromise ??= pipeline("automatic-speech-recognition", "Xenova/whisper-small");
  return transcriberPromise;
}

/**
 * Transcribes an arbitrary audio file (whatever format the phone's call-recording app saved —
 * m4a, amr, 3gp, mp3, ...) to Korean text. Converts to 16kHz mono PCM WAV with the bundled
 * ffmpeg binary first, since Whisper only accepts raw PCM samples.
 */
export async function transcribeAudioFile(inputPath) {
  const workDir = await mkdtemp(path.join(tmpdir(), "callsafe-stt-"));
  const wavPath = path.join(workDir, "audio.wav");

  try {
    await execFileAsync(ffmpegPath, [
      "-y",
      "-i", inputPath,
      "-ar", "16000",
      "-ac", "1",
      "-f", "wav",
      wavPath,
    ]);

    const samples = readPcm16MonoWav(await readFile(wavPath));
    const transcriber = await getTranscriber();
    const result = await transcriber(samples, { language: "korean", task: "transcribe" });
    return Array.isArray(result) ? result.map((r) => r.text).join(" ") : result.text;
  } finally {
    await rm(workDir, { recursive: true, force: true });
  }
}

export async function transcribeAudioBuffer(buffer, extensionHint = ".m4a") {
  const workDir = await mkdtemp(path.join(tmpdir(), "callsafe-stt-in-"));
  const inputPath = path.join(workDir, `input${extensionHint}`);
  try {
    await writeFile(inputPath, buffer);
    return await transcribeAudioFile(inputPath);
  } finally {
    await rm(workDir, { recursive: true, force: true });
  }
}

/** Parses a canonical 16-bit PCM WAV (as produced by our own ffmpeg call above) into Float32 samples in [-1, 1]. */
function readPcm16MonoWav(buffer) {
  const dataChunkOffset = buffer.indexOf(Buffer.from("data"));
  if (dataChunkOffset === -1) throw new Error("WAV data 청크를 찾을 수 없습니다.");
  const dataStart = dataChunkOffset + 8;
  const sampleCount = (buffer.length - dataStart) / 2;
  const samples = new Float32Array(sampleCount);
  for (let i = 0; i < sampleCount; i++) {
    samples[i] = buffer.readInt16LE(dataStart + i * 2) / 32768;
  }
  return samples;
}
