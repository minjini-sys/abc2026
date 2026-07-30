import { normalizeNumber } from "./entityExtraction.js";

// Demo fallback used whenever THECHEAT_API_KEY isn't set — mirrors the sample numbers already
// baked into the Android/Flutter UI mockups so a local demo stays consistent end-to-end.
const LOCAL_DEMO_BLACKLIST = new Map([
  ["01098765432", { reportCount: 48, reportType: "기관 사칭" }],
  ["01055558888", { reportCount: 32, reportType: "금융기관 사칭" }],
]);

/**
 * Looks up a phone/account number against 더치트's fraud-report database
 * (https://apidocs.thecheat.co.kr/). Falls back to a small local demo list when no API key is
 * configured so the rest of the pipeline stays testable without a 더치트 계정.
 *
 * TODO(real API): confirm the exact request/response shape against 더치트's current docs before
 * going live — this wrapper hasn't been exercised against a real key.
 */
export async function lookupBlacklist(number) {
  const normalized = normalizeNumber(number);
  const apiKey = process.env.THECHEAT_API_KEY;

  if (!apiKey) {
    const hit = LOCAL_DEMO_BLACKLIST.get(normalized);
    return hit
      ? { matched: true, source: "local-demo", ...hit }
      : { matched: false, source: "local-demo" };
  }

  try {
    const response = await fetch("https://apidocs.thecheat.co.kr/api/search", {
      method: "POST",
      headers: { "Content-Type": "application/json", Authorization: `Bearer ${apiKey}` },
      body: JSON.stringify({ keyword: normalized }),
    });
    if (!response.ok) throw new Error(`더치트 API responded ${response.status}`);
    const data = await response.json();
    return data?.count > 0
      ? { matched: true, source: "thecheat", reportCount: data.count, reportType: data.type ?? "미상" }
      : { matched: false, source: "thecheat" };
  } catch (error) {
    console.error("[blacklist] 더치트 lookup failed, treating as no-match:", error.message);
    return { matched: false, source: "thecheat-error" };
  }
}
