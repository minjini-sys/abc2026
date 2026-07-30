import { Router } from "express";
import { lookupWhitelist } from "../lib/whitelist.js";
import { lookupBlacklist } from "../lib/blacklist.js";
import { ruleBasedVerdict, polishNoteWithLlm } from "../lib/verdict.js";

export const checkNumberRouter = Router();

checkNumberRouter.post("/", async (req, res) => {
  const { number } = req.body ?? {};
  if (!number || typeof number !== "string") {
    return res.status(400).json({ error: "number(string)가 필요합니다." });
  }

  const [whitelist, blacklist] = await Promise.all([
    lookupWhitelist(number),
    lookupBlacklist(number),
  ]);

  const verdict = ruleBasedVerdict({ subject: number, whitelist, blacklist, ragHits: [] });
  const polished = await polishNoteWithLlm(verdict, { subject: number, rawText: number });

  res.json({ subject: number, ...polished });
});
