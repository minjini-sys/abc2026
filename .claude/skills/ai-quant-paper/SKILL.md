---
name: ai-quant-paper
description: AI 퀀트 메이커(현재 저장소 app/ 구현체)를 포용적 AI 지정공모전 논문(Word 2~4페이지)으로 작성·검증하는 오케스트레이터 스킬. "논문 써줘", "공모전 논문", "포용적 AI 논문", "AI 퀀트 메이커 논문화" 같은 요청에 사용한다. 저장소 코드를 직접 읽어 근거를 추출하고, 하위 스킬(repository-analysis, research-evidence, inclusive-ai-analysis, competitor-analysis, technical-writing, experiment-design, citation-verification, reviewer, docx-formatting)을 순서대로 호출/조정한다. 범용 논문 작성 스킬이 아니라 이 저장소 전용이다.
---

# AI 퀀트 메이커 논문 오케스트레이터

이 스킬은 `app/` 아래 실제 구현된 "AI 퀀트 메이커"(투자 초보자용 자연어 → 퀀트 가설 → 검증 게이트 → 백테스트 → 초보자용 설명 파이프라인)를 근거로, 2026 포용적 AI 지정공모전용 논문을 작성한다. **코드에 없는 기능을 있는 것처럼 쓰지 않는다**가 이 스킬 전체를 관통하는 원칙이다.

## 대상 저장소 구조 (고정 사실 — 매번 재확인할 것)

```
app/app.py                 Streamlit 4단계 UI (intro → interview → generating → cards → backtest)
app/core/schema.py         팩터 화이트리스트 + LLM JSON 검증 게이트
app/core/interview.py      인터뷰 질문 정의 + Claude API 가설 생성 + 규칙 기반 폴백
app/core/backtest.py       멀티팩터 백테스트 엔진 (순위 백분위 합성점수, 월간 리밸런싱, DCA)
app/core/explain.py        백테스트 결과 → 초보자용 설명 (LLM + 템플릿 폴백)
app/ui/theme.py, components.py   디자인 토큰 + 컴포넌트
app/scripts/make_synthetic_data.py   합성 팩터 패널 생성 (2015-2025, 300종목)
app/scripts/fetch_fmp.py             FMP 실데이터 수집 (제한적 — 무료 티어, 40종목 시도)
app/tests/test_backtest.py, test_backtest_real.py   스모크 테스트 (print 기반, pytest 아님)
.claude/skills/quant-hypothesis-generator/           interview.py가 시스템 프롬프트로 그대로 읽어들이는 스킬
.claude/skills/quant-hypothesis-generator-workspace/evals/, iteration-1/   실제 벤치마크 결과(benchmark.json)
```

이 목록이 실제 파일 구조와 어긋나면(파일 추가/삭제/개명) **저장소를 다시 읽고 이 목록보다 실제 상태를 우선**한다.

## 실행 순서

```
1. repository-analysis   → paper/evidence/repository-evidence.md
2. research-evidence      → paper/evidence/literature-evidence.md
3. competitor-analysis    → paper/evidence/competitor-evidence.md
4. inclusive-ai-analysis  → (repository-evidence.md 기반, 별도 섹션 또는 파일)
5. claim-evidence-matrix 작성 → paper/evidence/claim-evidence-matrix.md
6. technical-writing      → paper/drafts/outline.md → paper/drafts/paper-draft-v1.md
7. experiment-design      → 4단계 초안의 "실험 및 평가" 절 채움
8. citation-verification  → paper/references/citation-check.md
9. reviewer               → paper/drafts/reviewer-report.md
10. technical-writing (수정) → paper/drafts/paper-draft-v2.md
11. docx-formatting        → paper/final/ai-quant-maker-paper.docx + final-validation-report.md
```

**단계를 건너뛰지 않는다.** 특히 1(repository-analysis)을 생략하고 바로 초안을 쓰면 코드에 없는 기능을 서술할 위험이 커진다. 사용자가 "그냥 초안부터 써줘"라고 요청해도, 최소한 repository-analysis 결과가 이미 존재하는지 확인하고 없으면 먼저 생성한다.

## 절대 규칙 (모든 하위 스킬에 적용)

- 코드에 없는 기능을 구현된 것처럼 쓰지 않는다.
- FMP API 키 존재 = 실데이터 연동 완료가 아니다. `app/data/factors_fmp.parquet`가 실제로 존재하고 `app/app.py`의 `load_panel()`이 이를 우선 사용하는 것은 사실이지만, `app/scripts/fetch_fmp.py` docstring에 명시된 무료 티어 한계(약 40종목, 연간 재무데이터 forward-fill 근사)를 반드시 함께 기술한다. "완전한 실데이터 연동"이라고 쓰지 않는다.
- DB 미구축 상태를 구축된 것처럼 쓰지 않는다 (이 저장소에는 DB가 없다 — parquet 파일 캐시만 있음).
- 합성 데이터 백테스트 결과를 실제 투자 성과처럼 해석하지 않는다.
- 사용자가 인터뷰에서 예시로 입력하는 "연 5%", "연 15%" 등은 서비스의 성능 목표나 보장 수익이 아니라 사용자 입력값이다.
- 금융 자문 서비스로 오해될 표현을 피한다.
- 존재하지 않는 논문/URL/DOI를 만들지 않는다. 확인 안 되면 `[출처 확인 필요]`.
- 홍보 문구(혁신적인, 완벽한, 세계 최초, 누구나, 무조건, 안정적인 수익, 압도적인 성능, 초등학생도) 금지. 학술 문체(본 연구는 ~을 제안한다, 구현 결과 ~함을 확인하였다) 사용.
- 페이지 수를 맞추려고 글자 크기·여백을 임의로 축소하지 않는다.

## 벤치마크 수치 사용 시 주의

`.claude/skills/quant-hypothesis-generator-workspace/iteration-1/benchmark.json`에 스킬 유무 비교 실측 데이터가 있다 (with_skill 통과율 100%, without_skill 평균 36.7%±6.35%p, eval 3종 × 각 1회 실행). 이 수치는 실제 데이터이므로 인용 가능하지만:
- `executor_model`/`analyzer_model` 필드가 `"<model-name>"`으로 미기록 상태다 — 논문에 모델명을 특정하지 않거나 `[출처 확인 필요: 벤치마크 실행 모델명]`으로 표시한다.
- `eval_metadata.json`은 "runs_per_configuration: 3"이라고 적지만 `benchmark.json`의 실제 run 배열에는 각 eval·설정 조합당 run이 1개씩만 있다(3 evals × 2 configs = 6 runs, 반복 실행 없음). "3회 반복 측정"이라고 쓰지 말고 "평가 시나리오 3종, 조건당 1회 실행"으로 정확히 기술한다.
- 이 벤치마크는 가설 생성 단계(quant-hypothesis-generator 스킬)의 출력 품질에 대한 것이지, 전체 서비스의 사용자 실험이 아니다. RQ2(검증 게이트)의 근거가 아니라 RQ1(자연어 인터뷰의 실행 가능한 전략 변환)의 보조 근거로 사용한다.

## 산출물 트리 (최종 목표)

```
paper/
├── evidence/{repository-evidence.md, literature-evidence.md, competitor-evidence.md, claim-evidence-matrix.md}
├── drafts/{outline.md, paper-draft-v1.md, paper-draft-v2.md, reviewer-report.md}
├── figures/{system-architecture.mmd, .svg, .png}
├── references/{references.md, citation-check.md}
└── final/{ai-quant-maker-paper.docx, final-validation-report.md}
```
