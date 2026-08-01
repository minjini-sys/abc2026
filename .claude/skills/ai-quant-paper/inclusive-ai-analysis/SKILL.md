---
name: inclusive-ai-analysis
description: AI 퀀트 메이커 구현이 실제로 어떤 포용성 장벽을 낮추는지, repository-evidence.md의 코드 근거에 기반해 지식/전문용어/코딩/위험이해/외부의존성/UI접근성 관점으로 분석하는 스킬. 포용성 주장을 과장하지 않고 검증되지 않은 주장(모든 연령대, 손실 방지, 안정적 수익 등)을 걸러낸다. "포용성 분석해줘", "포용적 AI 관점 정리해줘"에 사용한다.
---

# Inclusive AI Analysis

포용성을 마케팅 문구가 아니라 저장소에 실제로 존재하는 설계 결정으로 정의한다. `repository-analysis` 스킬의 출력(`paper/evidence/repository-evidence.md`)을 먼저 읽고, 그 안의 코드 근거만 사용한다.

## 네 가지 관점과 매핑할 코드 근거

| 관점 | 정의 | 대응하는 구현 (반드시 코드로 확인 후 인용) |
|---|---|---|
| 지식 포용성 | 퀀트 지식 없이도 서비스 이용 가능 | `core/interview.py`의 5문항 인터뷰(`INTERVIEW_QUESTIONS`)가 "팩터", "리밸런싱" 같은 용어 없이 일상어로 질문을 구성 |
| 언어 포용성 | 전문용어 대신 일상 한국어 입력/출력 | `core/explain.py`의 시스템 프롬프트("중학생이 이해할 비유로 4~6문장"), `_template()` 폴백 문구, `ui/components.py`의 `factor_chips()`가 팩터를 한글명+화살표로 표시 |
| 기술 포용성 | 코딩/팩터 설계/백테스트 구현 경험 없이 전략 생성·검증 가능 | 사용자는 버튼 클릭만 하고 `core/backtest.py`의 `run_backtest`가 내부에서 전부 계산. 조건식을 직접 짜지 않음 |
| 운영 포용성 | 외부 API 실패·키 부재에도 핵심 흐름 체험 가능 | `interview.py`의 `_rule_based_fallback`, `explain.py`의 `_template` — 둘 다 `except Exception`으로 데모 연속성 확보 |

## 장벽별 분석 절차

1. **지식 장벽**: 인터뷰 질문 5개 각각이 퀀트 용어를 쓰는지 실제로 확인한다 (`interview.py`의 `INTERVIEW_QUESTIONS` 리스트를 읽는다).
2. **전문 용어 장벽**: `.claude/skills/quant-hypothesis-generator/SKILL.md`의 "역할과 태도" 절(비유 설명 규칙)과 `explain.py`의 시스템 프롬프트를 대조해, 용어 설명이 인터뷰 단계와 결과 설명 단계 양쪽에 모두 있는지 확인한다.
3. **코딩 장벽**: 사용자가 조건식을 직접 입력하는 UI 요소가 있는지 `app.py`를 확인한다 — 없으면 "사용자가 조건식을 직접 작성하지 않는다"고 명확히 쓴다.
4. **위험 이해 장벽**: `core/schema.py`의 `Hypothesis.risk_scenarios`, `counter_argument` 필드가 UI에 실제로 렌더링되는지(`ui/components.py`) 확인하고, `explain.py`가 최악의 해 수익률을 계산해 보여주는 로직(`_facts`, `_template`)을 근거로 삼는다.
5. **외부 API 의존성**: 폴백이 "예외 처리"로 끝나는 게 아니라 사용자에게 다른 경험을 주지 않고 흐름을 계속하게 하는 설계임을 `ss.warnings`(app.py)가 UI에 어떻게 표시되는지로 뒷받침한다.
6. **UI 접근성**: `ui/theme.py`의 다크모드 대응, `prefers-reduced-motion` 처리, 48px 버튼 최소 높이 등 접근성 관련 CSS를 코드에서 직접 확인한다. 스크린리더 대응이나 WCAG 준수 테스트는 저장소에 없으므로 "접근성을 검증했다"고 쓰지 않는다 — "접근성을 고려한 디자인 토큰을 사용했다" 정도로 제한한다.

## 금지 표현 체크리스트 (섹션 5 그대로 적용)

다음은 현재 구현으로 검증되지 않았으므로 쓰지 않는다: 모든 연령대가 쉽게 사용할 수 있다 / 초등학생도 사용할 수 있다 / 투자 손실을 방지할 수 있다 / 안정적인 수익을 보장한다 / 전문 투자자보다 높은 성과를 낸다.
검증되지 않은 긍정적 효과는 "기대 효과", "설계 목표", "향후 검증 과제" 중 하나로 명시적으로 분류해서 쓴다 — 확정된 결과처럼 쓰지 않는다.

## 출력

`paper/evidence/repository-evidence.md`에 "포용성 분석" 섹션을 추가하거나(권장), 별도로 관리하려면 `paper/evidence/inclusive-ai-evidence.md`를 만든다. 반드시 위 표 형식(관점 → 정의 → 코드 근거 → 논문 표현 → 미검증 시 분류)을 따른다.
