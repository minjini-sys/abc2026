---
name: research-evidence
description: AI 퀀트 메이커 논문에 필요한 실제 학술 문헌(포용적 AI, 인간 중심 AI, 설명가능한 AI, LLM 출력 검증/환각 통제, 자연어 인터페이스, 알고리즘 트레이딩, 퀀트 백테스트, 금융 AI, 노코드 투자 플랫폼)을 조사해 paper/evidence/literature-evidence.md로 정리하는 스킬. ai-quant-paper 오케스트레이터의 2단계. "관련 연구 찾아줘", "참고문헌 조사해줘" 같은 요청에 사용한다.
---

# Research Evidence

논문의 "관련 연구" 절과 본문 인용에 쓸 실제 문헌을 조사한다. **존재하는지 확인되지 않은 논문·저자·연도·DOI를 만들지 않는다.**

## 조사 영역

- Inclusive AI / 포용적 AI
- Human-Centered AI
- Explainable AI (XAI), 특히 금융 도메인
- LLM output validation, structured output, schema-constrained generation
- LLM hallucination 통제 / guardrail 설계
- Natural language interfaces to structured systems (NL-to-SQL, NL-to-code 등 유사 구조와의 비교 관점)
- Algorithmic trading / systematic investing
- Quantitative backtesting methodology (팩터 투자, 룩어헤드 바이어스, 오버피팅 경고 등)
- Financial AI / robo-advisory
- No-code / low-code investment platforms

## 절차

1. WebSearch로 실제 존재하는 논문·공식 문서를 찾는다. 검색 없이 기억에서 문헌 정보를 생성하지 않는다.
2. 찾은 각 문헌에 대해 저자·제목·연도·출처(학술지/컨퍼런스/URL)를 실제 검색 결과에서 그대로 옮긴다. 하나라도 확인 안 되면 그 문헌 전체를 버리거나 `[출처 확인 필요]`로 표시한다 — 일부만 지어내지 않는다.
3. 각 문헌이 본 연구의 어떤 주장을 뒷받침하는지 연결한다 (예: RQ2의 "LLM 출력 검증" 관련 문헌은 `core/schema.py`의 검증 게이트 설계 근거로 연결).
4. DOI나 URL은 검색 결과에 실제로 나타난 것만 기록한다. 형식이 그럴듯하다고 추정해서 만들지 않는다.

## 각 문헌 레코드 형식

```markdown
### [영역] 제목
- 저자:
- 연도:
- 출처: (학술지명/권/호/쪽수 또는 컨퍼런스명/개최지/개최년도 또는 URL)
- 핵심 내용: (2~3문장)
- 본 연구와의 관련성: (RQ1/RQ2/RQ3 중 무엇을, 어떻게 뒷받침하는지)
- 본문 인용 예정 위치: (예: 관련 연구 절, 서론 문제 정의)
- 검증: URL 접속 확인 여부 / DOI 확인 여부 / [출처 확인 필요]
```

## 출력

`paper/evidence/literature-evidence.md`. 조사를 마치면 반드시 `citation-verification` 스킬이 이 파일을 다시 검사하도록 한다 — 이 스킬 자체는 초벌 조사이지 최종 검증이 아니다.
