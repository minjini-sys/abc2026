"""① 인터뷰·가설 생성기 — Claude API.

app/prompts/quant-hypothesis-generator/ 의 프롬프트를 시스템 프롬프트로 사용한다.
이 폴더가 곧 단일 진실 소스이며, .claude/skills/quant-hypothesis-generator는 여기를
가리키는 포인터일 뿐이다(Claude Code 개발 편의용, 저장소에는 올리지 않음).
ANTHROPIC_API_KEY가 없으면 규칙 기반 폴백으로 동작해 데모가 죽지 않는다.
"""
import json
import re
from pathlib import Path

from .factor_lab import horizon_bucket, return_target_bucket
from .schema import Hypothesis, parse_hypotheses

MODEL = "claude-sonnet-5"
_PROMPT_DIR = Path(__file__).resolve().parents[1] / "prompts" / "quant-hypothesis-generator"
_RECS_PATH = Path(__file__).resolve().parents[1] / "data" / "factor_recs.json"

# UI가 렌더링하는 인터뷰 질문 (프롬프트 1단계와 동일)
INTERVIEW_QUESTIONS = [
    {"key": "monthly_amount_krw", "q": "한 달에 얼마 정도 투자할 수 있어요?",
     "options": [("5만원", 50_000), ("10만원", 100_000), ("30만원", 300_000), ("50만원 이상", 500_000)]},
    {"key": "target_annual_return_pct", "q": "1년에 몇 % 정도 벌면 만족할 것 같아요?",
     "hint": "은행 예금은 약 3%, 미국 주식시장 평균은 약 8~10%예요",
     "options": [("은행보다만 (4~5%)", 5), ("시장 평균만큼 (8~10%)", 9), ("공격적으로 (15%+)", 15)]},
    {"key": "horizon_years", "q": "이 돈을 몇 년 동안 안 빼고 둘 수 있어요?",
     "options": [("1년", 1), ("3년", 3), ("5년 이상", 5)]},
    {"key": "risk_tolerance", "q": "1년 뒤 계좌가 -20%라면 어떻게 할 것 같아요?",
     "options": [("다 판다 (low)", "low"), ("그냥 둔다 (medium)", "medium"), ("더 산다 (high)", "high")]},
    {"key": "interests", "q": "끌리는 쪽은? (복수 선택 가능)",
     "options": [("배당 — 월세처럼 따박따박", "dividend"), ("성장 — 미래에 크게", "growth"),
                 ("안정 — 잃지 않기", "stability"), ("AI/테크", "tech")]},
]


def _load_factor_recs() -> dict | None:
    if not _RECS_PATH.exists():
        return None
    try:
        return json.loads(_RECS_PATH.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return None


def _lookup_recs(profile: dict, recs: dict | None) -> dict | None:
    """profile(risk_tolerance, horizon_years, target_annual_return_pct)에 맞는
    factor_recs.json의 조합 1개를 찾아 반환. 없으면 None."""
    if not recs:
        return None
    hz = horizon_bucket(int(profile.get("horizon_years", 3)))
    risk = profile.get("risk_tolerance", "medium")
    ret_bucket = return_target_bucket(float(profile.get("target_annual_return_pct", 9)))
    return recs.get("combos", {}).get(hz, {}).get(risk, {}).get(ret_bucket)


def recommend_for_remaining_horizon(
    risk_tolerance: str, target_annual_return_pct: float, remaining_years: float,
) -> dict | None:
    """실시간 추적 중, 처음 정한 투자기간이 얼마 안 남았을 때 "지금부터 남은 기간" 기준으로
    다시 보면 어떤 조합이 추천되는지 조회한다. 실제 보유 종목을 자동으로 바꾸진 않는다 —
    API 응답에 참고 정보로만 얹고, 반영 여부는 사용자가 "알고리즘 변경"으로 직접 선택한다.
    remaining_years가 0 이하(투자기간을 이미 넘김)이면 가장 짧은 버킷(1y)을 기준으로 삼는다."""
    recs = _load_factor_recs()
    if not recs:
        return None
    profile = {
        "horizon_years": max(remaining_years, 0.5),
        "risk_tolerance": risk_tolerance,
        "target_annual_return_pct": target_annual_return_pct,
    }
    combo = _lookup_recs(profile, recs)
    if not combo:
        return None
    return {
        "remaining_years_used": round(max(remaining_years, 0.5), 1),
        "horizon_bucket": horizon_bucket(int(round(max(remaining_years, 0.5)))),
        **combo,
    }


def _system_prompt() -> str:
    parts = []
    for name in ["prompt.md", "factor-glossary.md", "output-format.md"]:
        parts.append((_PROMPT_DIR / name).read_text(encoding="utf-8"))
    return (
        "당신은 아래 지침을 그대로 따르는 퀀트 투자 가설 생성기다.\n"
        "사용자 프로필이 JSON으로 주어지면 인터뷰는 생략하고(이미 완료됨) 바로 2단계(가설 생성)와 "
        "3단계(출력)를 수행한다. 마크다운 카드 3장과 마지막에 ```json 코드블록 하나를 출력한다.\n\n"
        + "\n\n---\n\n".join(parts)
    )


def _extract_json(text: str) -> dict | None:
    blocks = re.findall(r"```json\s*(.*?)```", text, re.S)
    for b in reversed(blocks):
        try:
            return json.loads(b)
        except json.JSONDecodeError:
            continue
    return None


def generate_hypotheses(profile: dict) -> tuple[str, list[Hypothesis], list[str]]:
    """프로필 → (마크다운 카드, 검증된 가설 목록, 경고). API 불가 시 규칙 기반 폴백."""
    recs = _load_factor_recs()
    try:
        return _generate_via_claude(profile, recs)
    except Exception as e:  # 키 없음, 네트워크 오류 등 — 데모는 계속되어야 한다
        md, hyps = _rule_based_fallback(profile, recs)
        return md, hyps, [f"오프라인 모드(규칙 기반)로 생성됨: {type(e).__name__}"]


def _generate_via_claude(profile: dict, recs: dict | None) -> tuple[str, list[Hypothesis], list[str]]:
    import anthropic

    client = anthropic.Anthropic()
    user_msg = "사용자 프로필:\n```json\n" + json.dumps(profile, ensure_ascii=False, indent=2) + "\n```"
    matched = _lookup_recs(profile, recs)
    if matched:
        user_msg += (
            "\n\n최신 IC 분석 결과 (투자기간·위험성향·목표수익률에 맞는 조합만 발췌, "
            "가설 A의 출발점으로 사용):\n"
            "```json\n" + json.dumps({
                "universe": recs["universe"],
                "current_regime": recs.get("current_regime"),
                "horizon_note": recs.get("horizon_note"),
                "caveat": recs["caveat"],
                "recommended_for_this_profile": matched,
            }, ensure_ascii=False, indent=2) + "\n```"
        )
    warnings: list[str] = []

    for attempt in range(2):
        response = client.messages.create(
            model=MODEL,
            max_tokens=8000,
            system=[{"type": "text", "text": _system_prompt(),
                     "cache_control": {"type": "ephemeral"}}],
            messages=[{"role": "user", "content": user_msg}],
        )
        if response.stop_reason == "refusal":
            raise RuntimeError("model refused")
        text = "".join(b.text for b in response.content if b.type == "text")

        payload = _extract_json(text)
        if payload:
            hyps, errors = parse_hypotheses(payload)
            if hyps:
                markdown = re.sub(r"```json\s*.*?```", "", text, flags=re.S).strip()
                return markdown, hyps, warnings + errors
            warnings += errors
        # 검증 실패 → 오류를 알려주고 1회 재생성
        user_msg += ("\n\n이전 출력의 JSON이 검증에 실패했다: "
                     + "; ".join(warnings or ["JSON 블록 없음"])
                     + "\nfactor-glossary의 팩터 키만 사용해 다시 출력하라.")

    raise RuntimeError("LLM 출력이 2회 연속 검증 실패")


def _rule_based_fallback(profile: dict, recs: dict | None = None) -> tuple[str, list[Hypothesis]]:
    """API 없이도 동작하는 성향별 기본 조합.

    factor_recs.json(IC 분석 결과)가 있으면 가설 A를 그 추천으로 대체한다 —
    LLM이 죽어도 데이터 기반 추천의 이점은 유지된다.
    """
    risk = profile.get("risk_tolerance", "low")
    interests = profile.get("interests", [])
    small = profile.get("monthly_amount_krw", 100_000) <= 100_000

    base = {
        "low": {"returnOnEquity": 2.0, "debtToEquityRatio": -2.0, "marketCap": 1.0},
        "medium": {"priceToBookRatio": -1.0, "returnOnEquity": 2.0, "epsgrowth": 1.0},
        "high": {"epsgrowth": 1.5, "operatingIncomeGrowth": 1.0, "returnOnEquity": 1.0},
    }[risk]
    if "dividend" in interests:
        base = {**base, "freeCashFlow": 1.5}

    hyp_a_nickname = "나에게 맞는 기본 조합"
    hyp_a_hypothesis = "성향에 맞춘 팩터 조합은 시장 평균 대비 안정적인 성과를 낼 것이다"
    hyp_a_intuition = "장사 잘 되는 가게를 합리적인 가격에 사는 것"
    hyp_a_risk = ["시장 전체 급락 시 함께 하락할 수 있음 (예: 2020년 3월, 2022년)"]
    ic_note = None

    combo = _lookup_recs(profile, recs)
    if combo and combo.get("used_factors"):
        base = combo["used_factors"]
        names = " · ".join(combo.get("factor_names", {}).values()) or "선택된 팩터"
        hyp_a_nickname = f"데이터가 고른 조합 ({names})"
        bt = combo.get("backtest_insample", {})
        hyp_a_hypothesis = (
            f"과거 데이터에서 예측력이 확인된 {names} 조합은 앞으로도 어느 정도 통할 것이다"
        )
        hyp_a_intuition = "여러 지표 중 실제로 '다음 달 잘 오른 종목'을 잘 맞혔던 것만 골라 썼어요"
        hyp_a_risk = [
            f"과거 데이터 기준 CAGR {bt.get('cagr_pct', '?')}%, 최대낙폭 {bt.get('mdd_pct', '?')}%였지만, "
            "이건 그 데이터에 가장 잘 맞는 조합을 고른 것이라 미래 성과는 이보다 낮을 수 있음",
        ]
        ic_note = combo.get("reasons", [])

    hyps = [
        Hypothesis(id="A", nickname=hyp_a_nickname,
                   hypothesis=hyp_a_hypothesis,
                   intuition=hyp_a_intuition,
                   used_factors=base,
                   risk_scenarios=hyp_a_risk,
                   counter_argument="알려진 팩터는 이미 가격에 반영되어 있을 수 있다",
                   fit="best_match", top_n=300, n_select=8 if small else 10),
        Hypothesis(id="B", nickname="덜 벌어도 덜 잃기",
                   hypothesis="현금 많고 빚 적은 초대형주는 폭락장에서 가장 잘 버틸 것이다",
                   intuition="비상금이 두둑한 집은 큰일이 생겨도 버틴다",
                   used_factors={"freeCashFlow": 2.0, "debtToEquityRatio": -2.0, "marketCap": 2.0},
                   risk_scenarios=["상승장에서 시장 평균에 못 미칠 수 있음"],
                   counter_argument="지나친 안전 추구는 수익 기회를 놓친다",
                   fit="safer", top_n=300, n_select=5),
        Hypothesis(id="C", nickname="성장에 베팅",
                   hypothesis="이익이 빠르게 크는 회사는 높은 수익을 줄 수 있지만 크게 출렁일 것이다",
                   intuition="손님이 늘고 있는 가게에 미리 투자하기",
                   used_factors={"epsgrowth": 2.0, "netIncomeGrowth": 1.0, "marketCap": -1.0},
                   risk_scenarios=["2022년 금리 인상기처럼 -30% 이상 급락 가능"],
                   counter_argument="과거의 성장이 미래를 보장하지 않는다",
                   fit="aggressive", top_n=300, n_select=10),
    ]
    md = "\n\n".join(
        f"## 가설 {h.id}. {h.nickname}\n\n**가설**: {h.hypothesis}\n\n**왜 그럴까**: {h.intuition}\n\n"
        f"**이럴 때 아플 수 있어요**: {h.risk_scenarios[0]}\n\n**만약 틀렸다면**: {h.counter_argument}"
        for h in hyps
    )
    if ic_note:
        md = "> 가설 A는 실제 시장 데이터의 IC(예측력) 분석 결과를 반영했어요.\n\n" + md
    md += "\n\n> ⚠️ 이 내용은 교육 목적의 가설이며 투자 권유가 아닙니다."
    return md, hyps
