import "dotenv/config";
import express from "express";
import cors from "cors";
import { checkNumberRouter } from "./routes/checkNumber.js";
import { analyzeTextRouter } from "./routes/analyzeText.js";
import { analyzeCallRouter } from "./routes/analyzeCall.js";
import { warmUpRag } from "./lib/rag.js";

const app = express();
app.use(cors());
app.use(express.json());

app.get("/api/health", (_req, res) => res.json({ ok: true }));
app.use("/api/check-number", checkNumberRouter);
app.use("/api/analyze-text", analyzeTextRouter);
app.use("/api/analyze-call", analyzeCallRouter);

const PORT = process.env.PORT ?? 4000;

app.listen(PORT, () => {
  console.log(`콜세이프 백엔드가 http://localhost:${PORT} 에서 실행 중입니다.`);
  warmUpRag()
    .then(() => console.log("[rag] 임베딩 인덱스 준비 완료."))
    .catch((error) => console.error("[rag] 인덱스 준비 실패:", error));
});
