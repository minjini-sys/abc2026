# 콜세이프 (CallSafe) — Backend

전화번호·문자·통화 텍스트를 받아서 위험/주의/안전을 판정하는 서버. Android/Flutter 클라이언트가
이 API를 호출합니다.

## 판정 파이프라인

```
입력 (번호 또는 텍스트)
  → 엔티티 추출 (전화번호/계좌번호/URL, 정규식 기반)
  → 화이트리스트 대조 (공식기관 연락처, data/whitelist.json)
  → 블랙리스트 대조 (더치트 API, 키 없으면 로컬 데모 목록으로 대체)
  → RAG 검색 (KISA/경찰청류 실제 피싱 패턴 5종, data/scam-patterns/*.md)
  → 규칙 기반 판정 (화이트리스트 > 블랙리스트 > RAG 유사도 > 기본값 순 우선순위)
  → (선택) LLM로 판정 이유를 쉬운 말로 다시 서술 — 판정 자체(위험/주의/안전)는 절대 안 바꿈
```

## RAG는 LangChain 패키지 없이 직접 구현했습니다

처음엔 `langchain` npm 패키지를 쓰려 했는데, 0.3.x가 `@langchain/core`에 다른 통합
패키지들과 충돌하는 버전 범위를 고정해놔서 `npm install`이 실패했습니다(`ERESOLVE`). 대신
Day2 커리큘럼의 "분할 → 임베딩 → 벡터스토어" 패턴을 그대로, `@xenova/transformers`
(all-MiniLM-L6-v2, 온디바이스 ONNX 임베딩 — API 키 불필요)로 직접 구현했습니다. 코사인
유사도도 직접 계산합니다(`src/lib/rag.js`).

## 실행

```bash
npm install
cp .env.example .env   # 채우지 않아도 규칙 기반 판정은 그대로 동작함
npm start
```

`ANTHROPIC_API_KEY` 없이도 서버는 완전히 동작합니다 — 판정(위험/주의/안전)과 근거는 규칙
기반으로 나오고, 키가 있으면 그 위에 자연어 설명만 더 쉬운 말로 다듬어줍니다.
`THECHEAT_API_KEY`가 없으면 더치트 API 대신 로컬 데모 블랙리스트(2건)로 대체됩니다.

## 실제로 테스트해본 것

```bash
curl -X POST localhost:4000/api/check-number -H "Content-Type: application/json" \
  -d '{"number":"1577-1000"}'
# → safe, "국민건강보험공단 고객센터의 공식 번호"

curl -X POST localhost:4000/api/check-number -H "Content-Type: application/json" \
  -d '{"number":"010-9876-5432"}'
# → danger, 로컬 데모 블랙리스트 매칭 (48건 신고)
```

문자열에 한글이 섞인 요청은 Windows Git-Bash에서 curl 인라인 `-d '...'` 인코딩이 깨질 수
있습니다 — `--data-binary @payload.json`처럼 파일로 넘기세요(실제 클라이언트의 HTTP 요청은
이 문제와 무관합니다, 순수 로컬 셸 테스트에서만 발생).

## 아직 안 한 것

- 더치트 API 연동은 실제 키로 검증 못 함 (`src/lib/blacklist.js`에 `TODO(real API)` 표시)
- `data/whitelist.json`은 잘 알려진 공공번호 8개짜리 시드 세트 — 실제로는 공공데이터포털의
  전체 공공기관 연락처 데이터셋으로 교체 필요
- Rate limiting, 인증 없음 (해커톤 데모 스코프)
