"""멀티팩터 백테스트 엔진 — 강의 Ch6 '나만의 퀀트 ETF' 로직의 모듈화 이식.

v1은 월간 데이터 기준 (리밸런싱 주기 = 데이터 주기 = 월간).
데이터 계약: DataFrame index=(date, symbol) MultiIndex,
컬럼 = FACTOR_GLOSSARY 키들 + "close" (월말 수정 종가, 미국 종목은 USD).

환율: 종목 가격이 USD인 실데이터(FMP)를 쓸 때, `fx_series`(월말 USD/KRW, app/data/usdkrw.parquet,
scripts/fetch_fx.py로 생성)를 넘기면 (1+USD수익률)×(1+환율변동률)-1 로 원화 환산 수익률을 적용한다.
넘기지 않으면(예: 합성 데이터) 환전 없이 그대로 사용한다 — 합성 데이터는 애초에 실제 통화 단위가
없는 가상 데이터라 환율 개념 자체가 적용되지 않는다.

경기 국면(Regime): `regime_series`(월별 "Expansion"/"Recession", app/data/regime.parquet,
scripts/fetch_regime.py로 생성, FRED 실업률 기반 Sahm Rule)를 넘기면, 그 달이 "Recession"으로
분류될 때는 그 달 동안 주식을 보유하지 않은 것으로 처리한다(수익률 0%, 거래비용 없음, 다음 달
회전율 계산도 보유 종목 없음 기준으로 리셋). 팩터 가중치를 국면별로 바꾸는 것이 아니라, 국면
자체가 "이번 달에 시장에 참여할지 말지"를 결정하는 온오프 스위치라는 점에 유의 — 이는 국면을
"팩터 조정"이 아니라 "노출 조정"에 쓰는 방식이며, 국면 판정에 쓰는 실업률 12개월 롤링 최솟값은
그 시점까지의 과거 데이터만 사용하므로 미래 정보 누수가 없다.
"""
from dataclasses import dataclass, field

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
    fx_applied: bool = False          # 원화 환산(환율 반영)이 적용됐는지
    regime_applied: bool = False      # 경기 국면 기반 노출 조정이 적용됐는지
    regime_curve: pd.Series | None = None   # 월별 국면 ("Expansion"/"Recession"), 적용 안 됐으면 None
    recession_months: int = 0         # 국면상 주식을 보유하지 않은 달 수
    holdings_last_price_usd: pd.Series = field(default_factory=lambda: pd.Series(dtype=float))  # 마지막 리밸런싱 시점 종가(USD)
    holdings_last_fx: float | None = None  # 마지막 리밸런싱 시점 USD/KRW 환율 (fx_series 없으면 None)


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
    fx_series: pd.Series | None = None,
    regime_series: pd.Series | None = None,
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
    holdings_last_price_usd = pd.Series(dtype=float)
    holdings_last_fx: float | None = None
    fx_hits = 0
    regime_hits = 0
    recession_months = 0
    regime_log = {}

    for t in range(len(dates) - 1):
        d_now, d_next = dates[t], dates[t + 1]

        if regime_series is not None and d_now in regime_series.index:
            regime_now = regime_series.loc[d_now]
            regime_log[d_next] = regime_now
            regime_hits += 1
            if regime_now == "Recession":
                # 불황 국면: 이번 달은 주식을 보유하지 않은 것으로 처리 (강의 Ch2의
                # "Expansion 구간에만 투자" 신호와 동일한 노출 온오프 방식)
                rets.append(0.0)
                held_prev = set()
                recession_months += 1
                continue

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
        port_ret = float(fwd.mean())  # 동일가중, USD 기준(환전 전)

        if fx_series is not None and d_now in fx_series.index and d_next in fx_series.index:
            fx_now, fx_next = fx_series.loc[d_now], fx_series.loc[d_next]
            if pd.notna(fx_now) and pd.notna(fx_next) and fx_now > 0:
                fx_ret = float(fx_next / fx_now - 1.0)
                port_ret = (1 + port_ret) * (1 + fx_ret) - 1.0
                fx_hits += 1

        turnover = len(set(common) - held_prev) / max(len(common), 1)
        rets.append(port_ret - turnover * cost)
        held_prev = set(common)

        # 마지막 시점 보유 종목 (점수 비례 비중) — 가격·환율은 가장 최신 데이터 시점(d_next) 기준
        if t == len(dates) - 2:
            w = picked.loc[common] - picked.loc[common].min() + 1e-9
            holdings_last = (w / w.sum() * 100).sort_values(ascending=False).round(2)
            holdings_last_price_usd = nxt.loc[common, "close"].reindex(holdings_last.index)
            if fx_series is not None and d_next in fx_series.index and pd.notna(fx_series.loc[d_next]):
                holdings_last_fx = float(fx_series.loc[d_next])

    monthly = pd.Series(rets, index=dates[1:], name="ret")
    equity = (1 + monthly).cumprod()
    regime_curve = pd.Series(regime_log, name="regime").reindex(monthly.index) if regime_log else None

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
        fx_applied=fx_hits > 0,
        regime_applied=regime_hits > 0,
        regime_curve=regime_curve,
        recession_months=recession_months,
        holdings_last_price_usd=holdings_last_price_usd,
        holdings_last_fx=holdings_last_fx,
    )
