"""① 인터뷰·가설 생성기 — Claude API.

quant-hypothesis-generator 스킬(.claude/skills)을 시스템 프롬프트로 사용한다.
스킬 파일이 곧 단일 진실 소스 — 스킬을 고치면 앱도 같이 좋아진다.
ANTHROPIC_API_KEY가 없으면 규칙 기반 폴백으로 동작해 데모가 죽지 않는다.
"""
import json
import re
from pathlib import Path

from .schema import Hypothesis, parse_hypotheses

MODEL = "claude-opus-5"
_SKILL_DIR = Path(__file__).resolve().parents[2] / ".claude" / "skills" / "quant-hypothesis-generator"

# UI가 렌더링하는 인터뷰 질문 (스킬 1단계와 동일)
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


def _system_prompt() -> str:
    parts = []
    for name in ["SKILL.md", "references/factor-glossary.md", "references/output-format.md"]:
        parts.append((_SKILL_DIR / name).read_text(encoding="utf-8"))
    return (
        "당신은 아래 스킬 정의를 그대로 따르는 퀀트 투자 가설 생성기다.\n"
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
    try:
        return _generate_via_claude(profile)
    except Exception as e:  # 키 없음, 네트워크 오류 등 — 데모는 계속되어야 한다
        md, hyps = _rule_based_fallback(profile)
        return md, hyps, [f"오프라인 모드(규칙 기반)로 생성됨: {type(e).__name__}"]


def _generate_via_claude(profile: dict) -> tuple[str, list[Hypothesis], list[str]]:
    import anthropic

    client = anthropic.Anthropic()
    user_msg = "사용자 프로필:\n```json\n" + json.dumps(profile, ensure_ascii=False, indent=2) + "\n```"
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


def _rule_based_fallback(profile: dict) -> tuple[str, list[Hypothesis]]:
    """API 없이도 동작하는 성향별 기본 조합 (factor-glossary 가이드 기반)."""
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

    hyps = [
        Hypothesis(id="A", nickname="나에게 맞는 기본 조합",
                   hypothesis="성향에 맞춘 팩터 조합은 시장 평균 대비 안정적인 성과를 낼 것이다",
                   intuition="장사 잘 되는 가게를 합리적인 가격에 사는 것",
                   used_factors=base,
                   risk_scenarios=["시장 전체 급락 시 함께 하락할 수 있음 (예: 2020년 3월, 2022년)"],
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
    md += "\n\n> ⚠️ 이 내용은 교육 목적의 가설이며 투자 권유가 아닙니다."
    return md, hyps
