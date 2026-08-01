# 출력 형식

## 1. 마크다운 가설 카드

각 가설을 이 구조로 출력한다:

```markdown
## 가설 A. [짧은 별명 — 예: "튼튼한 가게 싸게 사기"]

**가설**: [~한 주식은 ~할 것이다]

**왜 그럴까**: [일상 비유 1~3문장]

**종목 고르는 규칙**:
- [팩터 한글명] — [낮을수록/높을수록] 좋음 (중요도: 보통/높음)
- ...

**이럴 때 아플 수 있어요**: [구체적 실패 시나리오, 가능하면 과거 사례]

**만약 이 가설이 틀렸다면**: [반대 논리 한 줄]
```

카드 3개(A/B/C) 뒤에 "다음 단계" 안내를 붙인다: 어떤 카드가 끌리는지 고르면 과거 데이터로 검증(백테스트)해볼 수 있다는 것, 그리고 규칙을 말로 수정할 수 있다는 것("변동성 더 낮춰줘" 등).

## 2. JSON 블록

마크다운 카드 아래에 ```json 코드블록으로 붙인다. 스키마:

```json
{
  "user_profile": {
    "monthly_amount_krw": 100000,
    "target_annual_return_pct": 5,
    "horizon_years": 3,
    "risk_tolerance": "low | medium | high",
    "interests": ["dividend", "stability"],
    "is_minor_or_small_account": true,
    "assumed_defaults": ["여기에 인터뷰 없이 가정한 항목을 명시"]
  },
  "hypotheses": [
    {
      "id": "A",
      "nickname": "튼튼한 가게 싸게 사기",
      "hypothesis": "재무가 튼튼하면서 싸게 거래되는 주식은 시장 평균보다 안정적으로 오를 것이다",
      "intuition": "장사 잘 되는 가게를 세일할 때 사는 것과 같다",
      "used_factors": {
        "priceToBookRatio": -1.0,
        "returnOnEquity": 2.0,
        "debtToEquityRatio": -1.0
      },
      "universe": {"top_n": 3000, "top_quantile": 0.1, "n_select": 10},
      "rebalance": "monthly",
      "risk_scenarios": ["금리 급등기에 가치주도 함께 하락할 수 있음"],
      "counter_argument": "싼 주식은 싼 이유가 있을 수 있다 (가치 함정)",
      "fit": "best_match | safer | aggressive"
    }
  ],
  "disclaimer": "교육 목적의 가설이며 투자 권유가 아닙니다"
}
```

규칙:

- `used_factors`의 키는 반드시 `factor-glossary.md`의 팩터 키만 사용한다. 이 dict는 백테스트 엔진의 `used_factors` 파라미터에 그대로 들어간다.
- `universe.top_n`은 기본 3000, `top_quantile` 기본 0.1, `n_select`(최종 종목 수)는 소액 투자자일수록 작게(5~10).
- 사용자가 말하지 않아 가정한 값은 `assumed_defaults`에 반드시 기록한다.
