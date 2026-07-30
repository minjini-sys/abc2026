import Anthropic from "@anthropic-ai/sdk";

let anthropic;
function getAnthropic() {
  if (!process.env.ANTHROPIC_API_KEY) return null;
  anthropic ??= new Anthropic({ apiKey: process.env.ANTHROPIC_API_KEY });
  return anthropic;
}

/**
 * Combines a blacklist hit, a whitelist hit, and RAG-retrieved scam-pattern documents into a
 * single verdict. `type` is always decided by the rule below, deterministically — the LLM (when
 * an API key is configured) only rewrites `note` into plainer language grounded in the same
 * evidence, it never overrides the risk level itself.
 */
export function ruleBasedVerdict({ subject, whitelist, blacklist, ragHits }) {
  if (whitelist.matched) {
    return {
      type: "safe",
      note: `이 번호는 ${whitelist.name}의 공식 번호예요.`,
      evidence: [["공식기관 목록", "일치함"]],
    };
  }

  if (blacklist.matched) {
    return {
      type: "danger",
      note: `${subject}은(는) 보이스피싱으로 신고된 이력이 있어요.`,
      evidence: [
        ["최근 신고 건수", `${blacklist.reportCount}건`],
        ["신고 유형", blacklist.reportType],
      ],
    };
  }

  const topHit = ragHits[0];
  if (topHit && topHit.score > 0.4) {
    const title = topHit.text.split("\n")[0].replace(/^#\s*/, "");
    return {
      type: "caution",
      note: `"${title}" 패턴과 비슷한 특징이 있어요. 신고 이력은 아직 없지만 주의가 필요해요.`,
      evidence: [
        ["신고 이력", "없음"],
        ["유사 사기 유형", title],
      ],
    };
  }

  return {
    type: "caution",
    note: "신고 이력도, 공식기관 목록에 일치하는 정보도 없어요. 아직 확인이 더 필요해요.",
    evidence: [
      ["신고 이력", "없음"],
      ["공식기관 목록 일치", "일치하는 곳 없음"],
    ],
  };
}

/** Optional polish pass — only runs if ANTHROPIC_API_KEY is set. Never changes `type`. */
export async function polishNoteWithLlm(verdict, { subject, rawText }) {
  const client = getAnthropic();
  if (!client) return verdict;

  try {
    const message = await client.messages.create({
      model: "claude-sonnet-5",
      max_tokens: 200,
      system:
        "너는 고령층에게 보이스피싱 확인 결과를 설명하는 도우미야. 전문용어 없이, 2~3문장으로, " +
        "차분하고 안심시키는 말투로 설명해. 주어진 판정(위험/주의/안전)은 절대 바꾸지 말고, " +
        "왜 그렇게 판단했는지만 쉬운 말로 다시 써줘.",
      messages: [
        {
          role: "user",
          content: `대상: ${subject}\n판정: ${verdict.type}\n근거: ${JSON.stringify(verdict.evidence)}\n원문 일부: ${rawText.slice(0, 300)}`,
        },
      ],
    });
    const text = message.content.find((block) => block.type === "text")?.text;
    return text ? { ...verdict, note: text.trim() } : verdict;
  } catch (error) {
    console.error("[verdict] LLM polish failed, keeping rule-based note:", error.message);
    return verdict;
  }
}
