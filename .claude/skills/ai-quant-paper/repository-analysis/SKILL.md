---
name: repository-analysis
description: AI 퀀트 메이커 저장소(app/ 아래)를 직접 읽고, 논문에 쓸 수 있는 구현 사실을 코드 근거와 함께 추출해 paper/evidence/repository-evidence.md로 정리하는 스킬. ai-quant-paper 오케스트레이터의 1단계로 항상 가장 먼저 실행한다. "저장소 분석해줘", "구현 근거 뽑아줘", "코드에서 논문 쓸 근거 찾아줘" 같은 요청에 사용한다.
---

# Repository Analysis

저장소의 실제 코드를 읽고 "논문에서 주장 가능한 사실"만 추출한다. 코드를 보지 않고 추측하지 않는다.

## 절차

1. 다음 파일을 전부 읽는다(존재 여부와 최신 상태를 매번 다시 확인 — 캐시된 기억에 의존하지 않는다):
   - `app/app.py`
   - `app/core/schema.py`, `interview.py`, `backtest.py`, `explain.py`
   - `app/ui/theme.py`, `components.py`
   - `app/scripts/make_synthetic_data.py`, `fetch_fmp.py`
   - `app/tests/test_backtest.py`, `test_backtest_real.py`
   - `app/requirements.txt`
   - `app/data/` 안에 실제로 존재하는 파일 목록 (parquet 존재 여부로 "실데이터 연동 시도"와 "완료"를 구분)
   - `.claude/skills/quant-hypothesis-generator/SKILL.md` 및 `references/*.md` (interview.py가 시스템 프롬프트로 그대로 읽어들이는 파일 — 스킬이 곧 프로덕션 로직이라는 주장의 근거)
   - `.claude/skills/quant-hypothesis-generator-workspace/iteration-1/benchmark.json`, `benchmark.md` (존재하면)

2. 각 사실에 대해 다음 6개 필드를 채운다:
   - **주장**: 논문에 쓸 수 있는 한 문장
   - **근거 파일**: 저장소 상대 경로
   - **근거 함수/클래스**: 구체적 심볼명
   - **코드 위치**: `파일:줄번호` 형식
   - **논문에서 사용할 수 있는 표현**: 과장 없는 학술 문체 예시 문장
   - **과장 위험 여부**: 없음 / 주의(구체적으로 어떤 과장을 피해야 하는지) / 사용 불가(왜 사용하면 안 되는지)

3. 확인된 사실과 계획 문서(`PLAN.md`)의 "하려고 했던 것"을 반드시 구분한다. PLAN.md는 의도이지 구현 증거가 아니다 — PLAN.md만 근거로 "구현되었다"고 쓰지 않는다.

4. 코드에 있는데 UI 흐름에서 실제로 호출되지 않는 기능이 있다면(예: 미사용 함수) 그것도 기록하고 "미사용" 표시한다.

## 반드시 구분해서 기록할 항목

- **검증 게이트**: `core/schema.py`의 `FACTOR_GLOSSARY`(10개 팩터), `validate_used_factors`, `parse_hypotheses`. 테스트 근거: `tests/test_backtest.py`가 `magicIndicator` 같은 화이트리스트 밖 팩터를 넣고 `assert len(hyps) == 3`으로 차단을 검증.
- **이중 폴백 구조**: (a) 가설 생성 — `interview.py`의 `generate_hypotheses`가 `_generate_via_claude` 실패 시 `_rule_based_fallback` 실행. (b) 결과 설명 — `explain.py`의 `explain_result`가 `_explain_via_claude` 실패 시 `_template` 실행. 둘 다 `except Exception`으로 API 키 부재·네트워크 오류·거부(`stop_reason == "refusal"`)를 모두 흡수.
- **백테스트 엔진의 실제 계산 범위만** 기술: 순위 백분위 기반 합성점수(`_composite_scores`, z-score 아님), 시총 상위 `top_n` 유니버스 제한, 월간 리밸런싱, 거래비용(`cost_bps` 기본 20bp) 반영, CAGR/MDD/샤프/연변동성 계산식(`run_backtest` 함수 96~100번째 줄 부근), DCA(적립식) 시뮬레이션. 종목 선정에 실시간 매매나 브로커 연동은 없다 — 계산만 한다.
- **데이터 계층**: `app/data/factors_synthetic.parquet`(합성, 2015-01~2025-06, 300종목, `make_synthetic_data.py`가 시드 고정 난수로 생성 — 실제 시장과 통계적으로만 유사)와 `app/data/factors_fmp.parquet`(실데이터, `fetch_fmp.py`가 FMP 무료 티어로 약 40종목·5개 회계연도치 수집, 시총은 연간 지표를 월별로 forward-fill한 근사치)를 명확히 분리해서 기록한다. `app.py`의 `load_panel()`이 real 우선·synthetic 폴백임을 코드 위치와 함께 적는다.
- **스킬-프로덕션 결합**: `interview.py`의 `_system_prompt()`가 `.claude/skills/quant-hypothesis-generator/SKILL.md`와 `references/*.md`를 파일에서 직접 읽어 시스템 프롬프트로 사용 — 이는 "스킬 문서가 곧 단일 진실 소스"라는 설계상 특징이며 코드 주석(`interview.py` 최상단 docstring)에도 명시되어 있다.
- **테스트의 실제 성격**: `test_backtest.py`, `test_backtest_real.py`는 pytest 기반 단위 테스트가 아니라 `print` + 단일 `assert`로 구성된 스크립트형 스모크 테스트다. "포괄적 테스트 스위트"라고 쓰지 않는다.
- **UI/포용성 관련 구현**: `app.py`의 `profile["is_minor_or_small_account"]` 플래그, `ui/components.py`의 `disclaimer()`(투자 유의 문구), `factor_chips()`(팩터를 한글명+화살표로 시각화), `ui/theme.py`의 다크모드 대응·큰 터치 타깃(`min-height: 48px` 버튼).

## 출력

`paper/evidence/repository-evidence.md`에 다음 표 형식으로 저장한다.

```markdown
| 주장 | 근거 파일 | 근거 함수/클래스 | 코드 위치 | 논문 표현 예시 | 과장 위험 |
|---|---|---|---|---|---|
```

표 아래에 "확인된 사실" 절과 "논문에서 주장하면 안 되는 것" 절을 별도로 정리한다 (섹션 15의 금지사항 체크리스트를 그대로 대조 표로 만든다).
