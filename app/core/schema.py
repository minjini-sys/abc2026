"""가설 JSON 검증 게이트.

LLM 출력(used_factors 등)이 백테스트 엔진에 들어가기 전 반드시 여기를 통과한다.
팩터 화이트리스트는 .claude/skills/quant-hypothesis-generator/references/factor-glossary.md 와 동일.
"""
from dataclasses import dataclass, field

# 팩터 키 → (한글명, 기본 방향). 재무 팩터는 FMP 컬럼명과 1:1,
# 가격 파생 팩터(momentum_*, volatility_*)는 core/factor_lab.add_derived_factors가
# close 컬럼에서 계산해 패널에 추가한다.
FACTOR_GLOSSARY: dict[str, tuple[str, float]] = {
    "priceToEarningsRatio": ("PER", -1.0),
    "priceToBookRatio": ("PBR", -1.0),
    "evToEBITDA": ("EV/EBITDA", -1.0),
    "returnOnEquity": ("ROE", 1.0),
    "freeCashFlow": ("잉여현금흐름", 1.0),
    "debtToEquityRatio": ("부채비율", -1.0),
    "marketCap": ("시가총액", 1.0),
    "epsgrowth": ("EPS 성장률", 1.0),
    "netIncomeGrowth": ("순이익 성장률", 1.0),
    "operatingIncomeGrowth": ("영업이익 성장률", 1.0),
    "dividendYield": ("배당수익률", 1.0),  # FMP ratios.dividendYield (2026-08-04 추가, "배당" 관심사 반영용)
    # 가격 파생 팩터 (2026-07-31 factor-lab IC 검증 후 승격)
    "momentum_12_1": ("12-1개월 모멘텀", 1.0),
    "momentum_6m": ("6개월 모멘텀", 1.0),
    "volatility_6m": ("6개월 변동성", -1.0),
}

MAX_ABS_WEIGHT = 3.0


@dataclass
class Hypothesis:
    id: str
    nickname: str
    hypothesis: str
    intuition: str
    used_factors: dict[str, float]
    risk_scenarios: list[str]
    counter_argument: str
    fit: str  # best_match | safer | aggressive
    top_n: int = 3000
    top_quantile: float = 0.1
    n_select: int = 10
    rebalance: str = "monthly"


@dataclass
class ValidationResult:
    ok: bool
    errors: list[str] = field(default_factory=list)


def validate_used_factors(used_factors: dict) -> ValidationResult:
    errors = []
    if not used_factors:
        errors.append("used_factors가 비어 있음")
    for key, weight in (used_factors or {}).items():
        if key not in FACTOR_GLOSSARY:
            errors.append(f"화이트리스트에 없는 팩터: {key}")
            continue
        if not isinstance(weight, (int, float)) or weight == 0:
            errors.append(f"{key}: 가중치는 0이 아닌 숫자여야 함 (got {weight!r})")
        elif abs(weight) > MAX_ABS_WEIGHT:
            errors.append(f"{key}: |가중치| {MAX_ABS_WEIGHT} 초과 (got {weight})")
    return ValidationResult(ok=not errors, errors=errors)


def parse_hypotheses(payload: dict) -> tuple[list[Hypothesis], list[str]]:
    """LLM JSON 출력 → 검증된 Hypothesis 목록. 실패 항목은 오류 메시지로 반환."""
    hyps, errors = [], []
    for i, raw in enumerate(payload.get("hypotheses", [])):
        uf = raw.get("used_factors", {})
        check = validate_used_factors(uf)
        if not check.ok:
            errors.append(f"가설 {raw.get('id', i)}: " + "; ".join(check.errors))
            continue
        uni = raw.get("universe", {})
        hyps.append(Hypothesis(
            id=str(raw.get("id", chr(65 + i))),
            nickname=raw.get("nickname", ""),
            hypothesis=raw.get("hypothesis", ""),
            intuition=raw.get("intuition", ""),
            used_factors={k: float(v) for k, v in uf.items()},
            risk_scenarios=list(raw.get("risk_scenarios", [])),
            counter_argument=raw.get("counter_argument", ""),
            fit=raw.get("fit", "best_match"),
            top_n=int(uni.get("top_n", 3000)),
            top_quantile=float(uni.get("top_quantile", 0.1)),
            n_select=int(uni.get("n_select", 10)),
            rebalance=raw.get("rebalance", "monthly"),
        ))
    if not hyps:
        errors.append("유효한 가설이 하나도 없음")
    return hyps, errors
