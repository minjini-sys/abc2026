# ai-quant-paper Skill Suite

"AI 퀀트 메이커"(현재 저장소 `app/` 구현체)를 2026 포용적 AI 지정공모전 논문(Word 2~4페이지)으로 작성·검증하기 위한 Claude Code 전용 스킬 세트다. 범용 논문 작성 도구가 아니라, 이 저장소의 실제 코드·테스트·데이터를 근거로만 작성하도록 설계되었다.

## 스킬 목록과 역할

| 스킬 | 역할 | 주요 출력 |
|---|---|---|
| [`ai-quant-paper`](SKILL.md) | 오케스트레이터. 전체 순서 조정, 절대 규칙(과장 금지 등) 강제 | (조정만, 직접 산출물 없음) |
| [`repository-analysis`](repository-analysis/SKILL.md) | 저장소 코드를 읽고 논문에 쓸 구현 사실을 코드 위치와 함께 추출 | `paper/evidence/repository-evidence.md` |
| [`research-evidence`](research-evidence/SKILL.md) | 포용적 AI·XAI·LLM 검증·퀀트 백테스트 관련 실제 문헌 조사 | `paper/evidence/literature-evidence.md` |
| [`competitor-analysis`](competitor-analysis/SKILL.md) | 인텔리퀀트·퀀터스·젠포트 등 공식 자료 기준 비교 | `paper/evidence/competitor-evidence.md` |
| [`inclusive-ai-analysis`](inclusive-ai-analysis/SKILL.md) | 포용성을 4관점(지식/언어/기술/운영)으로 코드 근거와 함께 분석 | `repository-evidence.md`에 포용성 섹션 추가 |
| [`technical-writing`](technical-writing/SKILL.md) | 근거 파일들을 바탕으로 학술 문체 초안 작성 | `paper/drafts/outline.md`, `paper-draft-v1.md`, `paper-draft-v2.md` |
| [`experiment-design`](experiment-design/SKILL.md) | 완료/추가가능/실데이터필요/사용자연구필요 4단계로 실험 구분 | 실험 계획 (기술 문서에 삽입) |
| [`citation-verification`](citation-verification/SKILL.md) | 본문 인용과 참고문헌 목록의 정합성·정확성 검사 | `paper/references/citation-check.md`, `references.md` |
| [`reviewer`](reviewer/SKILL.md) | 학술/포용적AI공모전/금융전문가 3관점 비판적 검토 | `paper/drafts/reviewer-report.md` |
| [`docx-formatting`](docx-formatting/SKILL.md) | 제공된 Word 템플릿에 최종 삽입, 서식·분량·그림·참고문헌 검증 | `paper/final/ai-quant-maker-paper.docx`, `final-validation-report.md` |

## 호출 순서

```
repository-analysis
   → research-evidence
   → competitor-analysis
   → inclusive-ai-analysis
   → (claim-evidence-matrix.md 수기 정리)
   → technical-writing (outline → draft v1)
   → experiment-design (draft v1의 "구현 및 기능 검증" 절 채움)
   → citation-verification
   → reviewer
   → technical-writing (draft v2, 리뷰 반영)
   → docx-formatting
```

`ai-quant-paper`를 호출하면 이 순서를 오케스트레이션한다. 특정 단계만 다시 하고 싶으면 해당 하위 스킬을 직접 호출해도 된다(예: 인용만 다시 검사 → `citation-verification`).

## 핵심 제약 (모든 스킬 공통)

- 코드에 없는 기능을 구현된 것처럼 쓰지 않는다.
- FMP API 키 보유 ≠ 실데이터 연동 완료. `app/scripts/fetch_fmp.py`는 무료 티어 한계(약 40종목) 안에서 동작한다.
- DB 미구축을 구축된 것처럼 쓰지 않는다 (이 프로젝트에는 DB가 없다 — parquet 캐시만 있음).
- 합성 데이터 백테스트 결과를 실제 투자 성과로 해석하지 않는다.
- 사용자의 예시 입력("연 10%" 등)을 서비스 성능 목표나 보장 수익으로 쓰지 않는다.
- 존재하지 않는 참고문헌·URL·DOI를 만들지 않는다 — 확인 안 되면 `[출처 확인 필요]`.
- 홍보 문구 금지(혁신적인, 완벽한, 세계 최초, 누구나, 무조건, 안정적인 수익, 압도적인 성능, 초등학생도).
- 페이지 수를 맞추려고 글자 크기·여백을 임의로 줄이지 않는다.

## 산출물 트리

```
paper/
├── evidence/{repository-evidence.md, literature-evidence.md, competitor-evidence.md, claim-evidence-matrix.md}
├── drafts/{outline.md, paper-draft-v1.md, paper-draft-v2.md, reviewer-report.md}
├── figures/{system-architecture.mmd, .svg, .png}
├── references/{references.md, citation-check.md}
└── final/{ai-quant-maker-paper.docx, final-validation-report.md}
```
