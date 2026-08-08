"""③ 결과 설명기 — 백테스트 숫자를 초보자 눈높이 해석으로. LLM 불가 시 템플릿 폴백."""
import os

from .backtest import BacktestResult
from .llm_client import DEFAULT_MODEL, make_client
from .schema import Hypothesis

MODEL = os.getenv("OPENAI_EXPLAIN_MODEL", DEFAULT_MODEL)
OPENAI_EXPLAIN_TIMEOUT_SECONDS = float(os.getenv("OPENAI_EXPLAIN_TIMEOUT_SECONDS", "30"))


def explain_result(hyp: Hypothesis, r: BacktestResult, monthly_krw: float) -> str:
    try:
        return _explain_via_openai(hyp, r, monthly_krw)
    except Exception:
        return _template(hyp, r, monthly_krw)


def _facts(hyp: Hypothesis, r: BacktestResult, monthly_krw: float) -> str:
    worst_year = r.monthly_returns.groupby(r.monthly_returns.index.year).sum().idxmin()
    worst_ret = r.monthly_returns.groupby(r.monthly_returns.index.year).sum().min()
    regime_note = (
        f" / 경기 침체 국면으로 판단된 {r.recession_months}개월은 주식을 보유하지 않고 쉬어감"
        if r.regime_applied and r.recession_months > 0 else ""
    )
    return (
        f"전략: {hyp.nickname} / 연평균 수익률(CAGR) {r.cagr:.1%} / 최대낙폭(MDD) {r.mdd:.1%} / "
        f"샤프 {r.sharpe:.2f} / 연변동성 {r.ann_vol:.1%} / "
        f"적립식: 매달 {monthly_krw:,.0f}원 납입 총 {r.dca_contributed:,.0f}원 → 평가 {r.dca_final_value:,.0f}원 / "
        f"최악의 해: {worst_year}년 {worst_ret:+.1%}{regime_note}"
    )


def _explain_via_openai(hyp: Hypothesis, r: BacktestResult, monthly_krw: float) -> str:
    client = make_client(timeout=OPENAI_EXPLAIN_TIMEOUT_SECONDS)
    response = client.chat.completions.create(
        model=MODEL,
        # Gemini의 OpenAI 호환 엔드포인트는 답을 만들기 전에 눈에 안 보이는 "추론" 토큰을
        # 꽤 많이 쓴다(짧은 테스트 호출에서도 completion_tokens=1인데 total_tokens=118이
        # 나온 걸 실측함) — 예산이 빠듯하면(1000) 문장 중간에 잘려서 나온다. 여유 있게 잡는다.
        max_completion_tokens=2000,
        messages=[
            {
                "role": "system",
                "content": (
                    "당신은 투자 초보(10대 포함)에게 백테스트 결과를 설명하는 친절한 선생님이다. "
                    "중학생이 이해할 비유로 4~6문장. 반드시 포함: (1) 결과 요약 한 줄, "
                    "(2) 최악의 해에 얼마나 아팠을지와 '그때 팔지 않고 버틸 수 있었을까?' 질문, "
                    "(3) 과거 성과가 미래를 보장하지 않는다는 것. 경기 침체로 쉬어간 개월 수가 주어지면 "
                    "그것도 한 문장으로 짚어준다(왜 그런 개월엔 안 샀는지). 과장·권유 금지."
                ),
            },
            {"role": "user", "content": _facts(hyp, r, monthly_krw)},
        ],
    )
    text = response.choices[0].message.content or ""
    if not text:
        raise RuntimeError("empty model response")
    return text


def _template(hyp: Hypothesis, r: BacktestResult, monthly_krw: float) -> str:
    yearly = r.monthly_returns.groupby(r.monthly_returns.index.year).sum()
    worst_year, worst_ret = int(yearly.idxmin()), yearly.min()
    gain = r.dca_final_value - r.dca_contributed
    regime_sentence = (
        f" 참고로 경기 침체 국면으로 판단된 {r.recession_months}개월은 주식을 보유하지 않고 쉬어간 것으로 계산했어요."
        if r.regime_applied and r.recession_months > 0 else ""
    )
    return (
        f"매달 {monthly_krw:,.0f}원씩 이 규칙대로 투자했다면, 납입한 {r.dca_contributed:,.0f}원이 "
        f"{r.dca_final_value:,.0f}원이 됐을 거예요 ({gain:+,.0f}원). 연평균으로는 {r.cagr:.1%}씩 자란 셈이에요. "
        f"다만 가장 아팠던 순간에는 계좌가 고점 대비 {r.mdd:.1%}까지 내려갔고, "
        f"{worst_year}년에는 한 해에만 {worst_ret:+.1%}였어요. 그때 팔지 않고 버틸 수 있었을까요? "
        f"이 질문에 '아니오'라면 더 안전한 카드가 맞을 수 있어요.{regime_sentence} "
        f"그리고 기억하세요 — 과거에 잘됐다는 것이 미래를 보장하지는 않아요."
    )
