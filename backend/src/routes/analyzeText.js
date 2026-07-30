import { Router } from "express";
import { extractEntities } from "../lib/entityExtraction.js";
import { lookupWhitelist } from "../lib/whitelist.js";
import { lookupBlacklist } from "../lib/blacklist.js";
import { searchScamPatterns } from "../lib/rag.js";
import { ruleBasedVerdict, polishNoteWithLlm } from "../lib/verdict.js";

export const analyzeTextRouter = Router();

analyzeTextRouter.post("/", async (req, res) => {
  const { text } = req.body ?? {};
  if (!text || typeof text !== "string") {
    return res.status(400).json({ error: "text(string)가 필요합니다." });
  }

  const { phones, accounts, urls } = extractEntities(text);
  const subjectNumber = phones[0] ?? accounts[0] ?? null;

  const [whitelist, blacklist, ragHits] = await Promise.all([
    subjectNumber ? lookupWhitelist(subjectNumber) : { matched: false, name: null },
    subjectNumber ? lookupBlacklist(subjectNumber) : { matched: false, source: "no-number" },
    searchScamPatterns(text),
  ]);

  const subject = subjectNumber ?? "이 문자";
  const verdict = ruleBasedVerdict({ subject, whitelist, blacklist, ragHits });
  const polished = await polishNoteWithLlm(verdict, { subject, rawText: text });

  res.json({
    subject,
    entities: { phones, accounts, urls },
    ...polished,
  });
});
