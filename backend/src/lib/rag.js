import { readdirSync, readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import path from "node:path";
import { pipeline } from "@xenova/transformers";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const PATTERNS_DIR = path.join(__dirname, "../../data/scam-patterns");

// Local, on-device embeddings (all-MiniLM-L6-v2 via ONNX) — no API key, nothing leaves the
// server. Mirrors the Day2 curriculum's "PDF 분할 → 임베딩 → 벡터스토어" pattern, hand-rolled
// instead of via the `langchain` package: its 0.3.x line pins a peer `@langchain/core` range
// that conflicted with every other current LangChain integration package during `npm install`.
let extractorPromise;
function getExtractor() {
  extractorPromise ??= pipeline("feature-extraction", "Xenova/all-MiniLM-L6-v2");
  return extractorPromise;
}

async function embed(text) {
  const extractor = await getExtractor();
  const output = await extractor(text, { pooling: "mean", normalize: true });
  return Array.from(output.data);
}

function cosineSimilarity(a, b) {
  let dot = 0;
  for (let i = 0; i < a.length; i++) dot += a[i] * b[i];
  return dot; // vectors are already normalized, so the dot product *is* cosine similarity
}

let indexPromise;
function getIndex() {
  indexPromise ??= buildIndex();
  return indexPromise;
}

async function buildIndex() {
  const files = readdirSync(PATTERNS_DIR).filter((f) => f.endsWith(".md"));
  const docs = files.map((file) => ({
    id: file,
    text: readFileSync(path.join(PATTERNS_DIR, file), "utf-8"),
  }));
  const embeddings = await Promise.all(docs.map((d) => embed(d.text)));
  return docs.map((doc, i) => ({ ...doc, embedding: embeddings[i] }));
}

/** Returns the top-`k` most relevant scam-pattern documents for `query`. */
export async function searchScamPatterns(query, k = 2) {
  const index = await getIndex();
  const queryEmbedding = await embed(query);
  return index
    .map((doc) => ({ ...doc, score: cosineSimilarity(queryEmbedding, doc.embedding) }))
    .sort((a, b) => b.score - a.score)
    .slice(0, k);
}

/** Call once at server startup so the first real request isn't stuck paying the model-load cost. */
export function warmUpRag() {
  return getIndex();
}
