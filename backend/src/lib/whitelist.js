import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import path from "node:path";
import { normalizeNumber } from "./entityExtraction.js";

const __dirname = path.dirname(fileURLToPath(import.meta.url));

// Small seed set of well-known official numbers for the demo. Production should pull the
// full public-institution contact dataset from data.go.kr instead of this hand-curated list.
const RAW = JSON.parse(readFileSync(path.join(__dirname, "../../data/whitelist.json"), "utf-8"));

const BY_NUMBER = new Map(RAW.map((entry) => [normalizeNumber(entry.number), entry.name]));

/** Returns the official institution name if `number` matches a known whitelist entry. */
export function lookupWhitelist(number) {
  const name = BY_NUMBER.get(normalizeNumber(number));
  return name ? { matched: true, name } : { matched: false, name: null };
}
