"""팩터 실험실 — IC(Information Coefficient) 기반 팩터 검증·조합 모듈.

강의 Ch6 '나만의 퀀트 ETF'의 방법론을 월간 패널에 맞게 이식:
  - IC_t = SpearmanCorr(방향 반영 팩터값_t, 다음달 수익률_t+1)  (크로스섹션)
  - 월별 수익률 상관 대신 "IC 시계열의 상관"으로 팩터 간 유사도를 측정
    (롱온리·동일 유니버스에서는 수익률 상관이 시장 방향성 때문에 전부 높게 나오므로)
  - IC 상관이 낮은 팩터끼리 조합해야 팩터 배분(Factor Allocation) 효과가 남

주의: 소규모 유니버스(예: FMP 무료 티어 25종목)에서는 한 달 크로스섹션 표본이
작아 IC가 매우 시끄럽다. 이 모듈의 IC 통계는 "팩터 발굴의 참고 신호"이지
통계적 확증이 아니다 — factor-lab 스킬의 과적합 가드레일과 함께 사용할 것.
"""
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from .schema import FACTOR_GLOSSARY

# 가격에서 파생되는 팩터 (재무 API 호출 없이 close 컬럼만으로 계산 가능).
# 이름·방향의 단일 진실 소스는 schema.FACTOR_GLOSSARY — 여기서는 어떤 키가
# "파생 계산 대상"인지만 정의한다.
_DERIVED_KEYS = ["momentum_12_1", "momentum_6m", "volatility_6m"]
DERIVED_FACTORS: dict[str, tuple[str, float]] = {k: FACTOR_GLOSSARY[k] for k in _DERIVED_KEYS}

MIN_CROSS_SECTION = 10   # 이보다 표본이 작은 달은 IC 계산 제외
MIN_IC_MONTHS = 12       # IC 통계를 신뢰하기 위한 최소 개월 수


def add_derived_factors(panel: pd.DataFrame) -> pd.DataFrame:
    """(date, symbol) 월간 패널에 가격 파생 팩터 컬럼을 추가해 반환."""
    close = panel["close"].unstack("symbol").sort_index()
    ret = close.pct_change()
    wide = {
        "momentum_12_1": close.shift(1) / close.shift(12) - 1.0,
        "momentum_6m": close / close.shift(6) - 1.0,
        "volatility_6m": ret.rolling(6).std(),
    }
    out = panel.copy()
    for name, df in wide.items():
        out[name] = df.stack().reindex(out.index)
    return out


def factor_direction(key: str) -> float:
    if key in FACTOR_GLOSSARY:
        return FACTOR_GLOSSARY[key][1]
    if key in DERIVED_FACTORS:
        return DERIVED_FACTORS[key][1]
    raise KeyError(f"알 수 없는 팩터: {key}")


def factor_korean_name(key: str) -> str:
    if key in FACTOR_GLOSSARY:
        return FACTOR_GLOSSARY[key][0]
    if key in DERIVED_FACTORS:
        return DERIVED_FACTORS[key][0]
    return key


def compute_ic_timeseries(panel: pd.DataFrame, factors: list[str], horizon_months: int = 1) -> pd.DataFrame:
    """월별 rank IC 시계열. 방향(direction)을 곱한 뒤 계산하므로 양수 IC = 의도대로 작동.

    horizon_months: 몇 개월 뒤 수익률과 비교할지 (기본 1 = 다음 달). HORIZON_MONTHS_BY_YEARS
    (12/36/60)로 인터뷰의 투자기간 선택지와 맞춘다.
    예측력이 "몇 개월 뒤"를 보느냐에 따라 달라진다는 것 자체가 팩터 투자의 잘 알려진
    특성이다 — 모멘텀은 3~12개월 구간에서 강하고, 가치는 더 오래 걸려 실현되는 경향이
    있다고 문헌에서 보고된다. horizon이 커질수록 겹치지 않는 관측치 수는 줄어드므로
    (전체 개월 수 - horizon), 패널 기간이 짧으면 긴 horizon은 통계적으로 못 쓸 수 있다 —
    이 프로젝트는 프리미엄 FMP로 패널을 ~20년까지 늘려 60개월 horizon도 180개 안팎의
    관측치를 확보했지만, 데이터가 갱신되어 기간이 짧아지면 이 가정을 재확인해야 한다.
    """
    dates = panel.index.get_level_values("date").unique().sort_values()
    rows, idx = [], []
    for t in range(len(dates) - horizon_months):
        snap = panel.xs(dates[t], level="date")
        nxt = panel.xs(dates[t + horizon_months], level="date")
        common = snap.index.intersection(nxt.index)
        if len(common) < MIN_CROSS_SECTION:
            continue
        fwd = (nxt.loc[common, "close"] / snap.loc[common, "close"] - 1.0)
        fwd = fwd.replace([np.inf, -np.inf], np.nan)
        row = {}
        for f in factors:
            if f not in snap.columns:
                row[f] = np.nan
                continue
            s = snap.loc[common, f].astype(float) * factor_direction(f)
            tmp = pd.concat([s.rename("factor"), fwd.rename("ret")], axis=1).dropna()
            row[f] = (tmp["factor"].rank().corr(tmp["ret"].rank())
                      if len(tmp) >= MIN_CROSS_SECTION else np.nan)
        rows.append(row)
        idx.append(dates[t])
    return pd.DataFrame(rows, index=idx)


# 인터뷰의 투자기간 선택지(1/3/5년)에 그대로 대응하는 forward horizon(개월).
# 프리미엄 FMP로 패널이 ~20년(240개월)까지 늘어난 뒤로는 5년(60개월) horizon도 겹치는
# 관측치가 180개월 남아 통계적으로 쓸 만하다 — 예전 5년치 패널(60개월)에서는 60개월
# horizon 자체가 계산 불가능했던 것과 다르다(데이터 갱신 시 이 가정을 재확인할 것).
HORIZON_MONTHS_BY_YEARS = {1: 12, 3: 36, 5: 60}


def horizon_bucket(horizon_years: int) -> str:
    """투자 기간(년) → factor_recs.json의 horizon 키. 인터뷰 선택지(1/3/5)와 정확히 대응.
    그 사이 값이 오면 가장 가까운 쪽으로 반올림한다."""
    closest = min(HORIZON_MONTHS_BY_YEARS, key=lambda y: abs(y - horizon_years))
    return f"{closest}y"


@dataclass
class FactorStat:
    key: str
    korean: str
    mean_ic: float
    icir: float          # mean/std — 예측력의 일관성
    hit_rate: float      # IC가 양수였던 달의 비율
    n_months: int


def summarize_ic(ic_df: pd.DataFrame) -> list[FactorStat]:
    stats = []
    for f in ic_df.columns:
        s = ic_df[f].dropna()
        if len(s) < MIN_IC_MONTHS:
            continue
        std = s.std()
        stats.append(FactorStat(
            key=f, korean=factor_korean_name(f),
            mean_ic=float(s.mean()),
            icir=float(s.mean() / std) if std > 0 else 0.0,
            hit_rate=float((s > 0).mean()),
            n_months=len(s),
        ))
    return sorted(stats, key=lambda x: x.icir, reverse=True)


def ic_correlation(ic_df: pd.DataFrame) -> pd.DataFrame:
    return ic_df.dropna(axis=1, thresh=MIN_IC_MONTHS).corr()


# 성향별 선호/기피 팩터 (인터뷰 프로필 반영 규칙)
PROFILE_RULES = {
    "low":    {"prefer": ["returnOnEquity", "debtToEquityRatio", "freeCashFlow", "volatility_6m", "marketCap"],
               "avoid": ["momentum_12_1", "momentum_6m", "epsgrowth", "netIncomeGrowth"]},
    "medium": {"prefer": [], "avoid": []},
    "high":   {"prefer": ["epsgrowth", "netIncomeGrowth", "operatingIncomeGrowth",
                          "momentum_12_1", "momentum_6m"],
               "avoid": []},
}


def return_target_bucket(target_annual_return_pct: float) -> str:
    """목표수익률(%) -> low/medium/high. 인터뷰 선택지(5/9/15)와 같은 경계값을 쓴다."""
    if target_annual_return_pct <= 6:
        return "low"
    if target_annual_return_pct >= 13:
        return "high"
    return "medium"


@dataclass
class ComboSuggestion:
    used_factors: dict[str, float]
    reasons: list[str] = field(default_factory=list)


def suggest_combo(
    stats: list[FactorStat],
    corr: pd.DataFrame,
    risk_tolerance: str = "medium",
    target_return_pct: float | None = None,
    max_factors: int = 4,
    max_abs_corr: float = 0.5,
    min_mean_ic: float = 0.0,
) -> ComboSuggestion:
    """ICIR 순으로 훑으며 (1) 평균 IC>기준 (2) 이미 뽑은 팩터들과 IC 상관 낮음
    (3) 성향 기피 목록 아님 인 팩터를 탐욕적으로 추가한다.

    risk_tolerance와 target_return_pct는 각자 독립적으로 선호/기피 팩터를 갖고,
    최종 선호·기피 목록은 둘의 합집합이다 — 목표수익률이 낮으면(위험 회피와 같은
    방향) 모멘텀/성장 팩터가 기피 목록에 추가되어 더 안전해지고, 높으면(위험 감수와
    같은 방향) 선호 목록에 추가되어 더 공격적이 된다. 다만 risk_tolerance의 기피
    목록은 target_return_pct로 절대 제거되지 않는다 — "손실을 못 견딘다"고 답한
    사람이 목표수익률을 높게 잡았다고 해서 그 회피가 사라지면 안 되기 때문이다
    (감내도는 안전 관련 신호라 수익 욕심으로 지워지지 않는다는 원칙은 유지)."""
    base = PROFILE_RULES.get(risk_tolerance, PROFILE_RULES["medium"])
    prefer = list(base["prefer"])
    avoid = list(base["avoid"])
    if target_return_pct is not None:
        bucket_rules = PROFILE_RULES.get(return_target_bucket(target_return_pct), {})
        for key in bucket_rules.get("prefer", []):
            if key not in prefer:
                prefer.append(key)
        for key in bucket_rules.get("avoid", []):
            if key not in avoid:
                avoid.append(key)
    rules = {"prefer": prefer, "avoid": avoid}
    picked: list[FactorStat] = []
    reasons: list[str] = []

    ordered = sorted(
        stats,
        key=lambda st: (st.key in rules["prefer"], st.icir),
        reverse=True,
    )

    def try_pick(corr_limit: float, relaxed: bool) -> None:
        for st in ordered:
            if len(picked) >= max_factors:
                return
            if any(p.key == st.key for p in picked):
                continue
            if st.mean_ic <= min_mean_ic:
                continue
            if st.key in rules["avoid"]:
                if not relaxed:
                    reasons.append(f"{st.korean}: 예측력은 있으나 성향({risk_tolerance})과 맞지 않아 제외")
                continue
            too_similar = None
            for p in picked:
                if st.key in corr.columns and p.key in corr.columns:
                    c = corr.loc[st.key, p.key]
                    if pd.notna(c) and abs(c) > corr_limit:
                        too_similar = (p, float(c))
                        break
            if too_similar:
                p, c = too_similar
                if not relaxed:
                    reasons.append(f"{st.korean}: {p.korean}와(과) IC 상관 {c:+.2f}로 역할이 겹쳐 제외")
                continue
            picked.append(st)
            suffix = " (상관 기준 완화 후 보충 채택)" if relaxed else ""
            reasons.append(
                f"{st.korean}: 평균 IC {st.mean_ic:+.3f}, ICIR {st.icir:+.2f}, "
                f"적중률 {st.hit_rate:.0%} ({st.n_months}개월) → 채택{suffix}"
            )

    try_pick(max_abs_corr, relaxed=False)
    if len(picked) < 2:
        # 단일 팩터는 "멀티"팩터가 아니다 — 상관 기준을 완화해 분산 효과를 확보
        try_pick(0.75, relaxed=True)

    used = {}
    for st in picked:
        weight = 2.0 if st is picked[0] else 1.0   # 가장 일관된 팩터에 가중
        used[st.key] = factor_direction(st.key) * weight
    return ComboSuggestion(used_factors=used, reasons=reasons)
