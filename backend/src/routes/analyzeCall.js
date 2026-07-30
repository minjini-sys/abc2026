import { Router } from "express";
import multer from "multer";
import { transcribeAudioBuffer } from "../lib/stt.js";
import { extractEntities } from "../lib/entityExtraction.js";
import { lookupWhitelist } from "../lib/whitelist.js";
import { lookupBlacklist } from "../lib/blacklist.js";
import { searchScamPatterns } from "../lib/rag.js";
import { ruleBasedVerdict, polishNoteWithLlm } from "../lib/verdict.js";

const upload = multer({ limits: { fileSize: 25 * 1024 * 1024 } }); // 25MB — a few minutes of call audio

export const analyzeCallRouter = Router();

analyzeCallRouter.post("/", upload.single("audio"), async (req, res) => {
  if (!req.file) {
    return res.status(400).json({ error: "multipart 'audio' 파일이 필요합니다." });
  }

  let transcript;
  try {
    const ext = "." + (req.file.originalname.split(".").pop() || "m4a");
    transcript = await transcribeAudioBuffer(req.file.buffer, ext);
  } catch (error) {
    console.error("[analyze-call] STT 실패:", error);
    return res.status(500).json({ error: "음성 인식에 실패했습니다." });
  }

  const { phones, accounts, urls } = extractEntities(transcript);
  const subjectNumber = phones[0] ?? accounts[0] ?? null;

  const [whitelist, blacklist, ragHits] = await Promise.all([
    subjectNumber ? lookupWhitelist(subjectNumber) : { matched: false, name: null },
    subjectNumber ? lookupBlacklist(subjectNumber) : { matched: false, source: "no-number" },
    searchScamPatterns(transcript || " "),
  ]);

  const subject = subjectNumber ?? "이 통화";
  const verdict = ruleBasedVerdict({ subject, whitelist, blacklist, ragHits });
  const polished = await polishNoteWithLlm(verdict, { subject, rawText: transcript });

  res.json({
    subject,
    transcript,
    entities: { phones, accounts, urls },
    ...polished,
  });
});
