"""멀티팩터 백테스트 엔진 — 강의 Ch6 '나만의 퀀트 ETF' 로직의 모듈화 이식.

v1은 월간 데이터 기준 (리밸런싱 주기 = 데이터 주기 = 월간).
데이터 계약: DataFrame index=(date, symbol) MultiIndex,
컬럼 = FACTOR_GLOSSARY 키들 + "close" (월말 수정 종가).
"""
from dataclasses import dataclass

import numpy as np
import pandas as pd

from .schema import Hypothesis


@dataclass
class BacktestResult:
    monthly_returns: pd.Series        # 포트폴리오 월간 수익률
    equity_curve: pd.Series           # 1원 시작 누적 가치
    cagr: float
    mdd: float                        # 최대낙폭 (음수, 예: -0.18)
    sharpe: float
    ann_vol: float
    dca_contributed: float            # 적립식: 총 납입액
    dca_final_value: float            # 적립식: 최종 평가액
    dca_curve: pd.Series              # 적립식 평가액 곡선
    holdings_last: pd.Series          # 마지막 리밸런싱 시점 보유 종목 → 비중(%)


def _composite_scores(df_month: pd.DataFrame, used_factors: dict[str, float]) -> pd.Series:
    """한 시점의 크로스섹션 합성 점수 (방향·가중치 반영).

    순위 백분위(-0.5~+0.5)를 쓴다 — 시가총액·현금흐름처럼 분포가 한쪽으로
    치우친 팩터에서 z-score가 소수 종목에 지배되는 왜곡을 막는다.
    """
    score = pd.Series(0.0, index=df_month.index)
    for factor, weight in used_factors.items():
        ranked = df_month[factor].rank(pct=True) - 0.5
        score = score.add(weight * ranked, fill_value=0.0)
    return score


def run_backtest(
    panel: pd.DataFrame,
    hyp: Hypothesis,
    monthly_krw: float = 100_000,
    cost_bps: float = 20.0,
    start: str | None = None,
    end: str | None = None,
) -> BacktestResult:
    dates = panel.index.get_level_values("date").unique().sort_values()
    if start:
        dates = dates[dates >= pd.Timestamp(start)]
    if end:
        dates = dates[dates <= pd.Timestamp(end)]
    if len(dates) < 13:
        raise ValueError("최소 13개월 데이터가 필요합니다")

    cost = cost_bps / 10_000
    rets, held_prev = [], set()
    holdings_last = pd.Series(dtype=float)

    for t in range(len(dates) - 1):
        d_now, d_next = dates[t], dates[t + 1]
        snap = panel.xs(d_now, level="date")
        # 유니버스: 시총 상위 top_n
        snap = snap.nlargest(min(hyp.top_n, len(snap)), "marketCap")
        snap = snap.dropna(subset=list(hyp.used_factors))
        if len(snap) < 10:
            rets.append(0.0)
            continue

        scores = _composite_scores(snap, hyp.used_factors)
        k = max(hyp.n_select, int(len(snap) * hyp.top_quantile))
        picked = scores.nlargest(min(k, len(scores)))

        nxt = panel.xs(d_next, level="date")
        common = picked.index.intersection(nxt.index)
        if len(common) == 0:
            rets.append(0.0)
            continue
        fwd = (nxt.loc[common, "close"] / snap.loc[common, "close"] - 1.0).clip(-0.9, 3.0)
        port_ret = float(fwd.mean())  # 동일가중

        turnover = len(set(common) - held_prev) / max(len(common), 1)
        rets.append(port_ret - turnover * cost)
        held_prev = set(common)

        # 마지막 시점 보유 종목 (점수 비례 비중)
        if t == len(dates) - 2:
            w = picked.loc[common] - picked.loc[common].min() + 1e-9
            holdings_last = (w / w.sum() * 100).sort_values(ascending=False).round(2)

    monthly = pd.Series(rets, index=dates[1:], name="ret")
    equity = (1 + monthly).cumprod()

    years = len(monthly) / 12
    cagr = float(equity.iloc[-1] ** (1 / years) - 1) if years > 0 else 0.0
    mdd = float((equity / equity.cummax() - 1).min())
    ann_vol = float(monthly.std() * np.sqrt(12))
    sharpe = float((monthly.mean() * 12) / ann_vol) if ann_vol > 0 else 0.0

    # 적립식(DCA): 매월 초 monthly_krw 납입 후 그 달 수익률 적용
    value, dca_vals = 0.0, []
    for r in monthly:
        value = (value + monthly_krw) * (1 + r)
        dca_vals.append(value)
    dca_curve = pd.Series(dca_vals, index=monthly.index, name="dca")

    return BacktestResult(
        monthly_returns=monthly,
        equity_curve=equity,
        cagr=cagr, mdd=mdd, sharpe=sharpe, ann_vol=ann_vol,
        dca_contributed=monthly_krw * len(monthly),
        dca_final_value=value,
        dca_curve=dca_curve,
        holdings_last=holdings_last,
    )
