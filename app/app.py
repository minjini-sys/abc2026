"""AI 퀀트 메이커 — 말만 하면 퀀트.

실행: streamlit run app/app.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd
import plotly.graph_objects as pgo
import streamlit as st
import streamlit.components.v1 as tv_components

from core.backtest import run_backtest
from core.explain import explain_result
from core.interview import INTERVIEW_QUESTIONS, generate_hypotheses
from core.live_tracker import can_track, list_trackings, refresh_tracking, start_tracking
from ui import components as ui
from ui import tradingview as tv
from ui.theme import inject

st.set_page_config(page_title="AI 퀀트 메이커", page_icon="🃏", layout="centered")
inject()

DATA_DIR = Path(__file__).parent / "data"
REAL_DATA = DATA_DIR / "factors_fmp.parquet"
SYNTHETIC_DATA = DATA_DIR / "factors_synthetic.parquet"
FX_DATA = DATA_DIR / "usdkrw.parquet"
REGIME_DATA = DATA_DIR / "regime.parquet"


@st.cache_data
def load_panel():
    """실데이터(FMP)가 있으면 우선 사용, 없으면 합성 데이터로 폴백.

    가격 파생 팩터(모멘텀·변동성)는 로드 시점에 close에서 계산해 추가한다.
    """
    from core.factor_lab import add_derived_factors

    if REAL_DATA.exists():
        return add_derived_factors(pd.read_parquet(REAL_DATA)), "real"
    return add_derived_factors(pd.read_parquet(SYNTHETIC_DATA)), "synthetic"


@st.cache_data
def load_fx():
    """월말 USD/KRW 환율 시계열. 실데이터(USD 표시 종목) 백테스트를 원화로 환산할 때만 사용한다."""
    if FX_DATA.exists():
        return pd.read_parquet(FX_DATA)["usdkrw"]
    return None


@st.cache_data
def load_regime():
    """월별 경기 국면(Expansion/Recession, FRED 실업률 기반 Sahm Rule). 실데이터·합성 데이터 모두에 적용 가능."""
    if REGIME_DATA.exists():
        return pd.read_parquet(REGIME_DATA)["regime"]
    return None


def data_caption(dates, n_symbols, source: str) -> str:
    span = f"{dates.min().date()} ~ {dates.max().date()}"
    if source == "real":
        return (f"실제 시장 데이터 (FMP) · {n_symbols}개 대형주 · {span}\n\n"
                f"무료 API 한도로 대형주 위주 {n_symbols}종목까지만 반영되어 있어요. "
                f"더 넓은 유니버스는 유료 데이터 연동 시 확장 예정이에요.")
    return (f"연습용 합성 데이터 · {n_symbols}개 종목 · {span}\n\n"
            f"아직 실제 시장 데이터가 연결되지 않아 통계적으로 비슷하게 만든 가상 데이터로 보여드려요.")


ss = st.session_state
ss.setdefault("step", "intro")
ss.setdefault("profile", {})


def go(step):
    ss.step = step
    st.rerun()


# ── 1. 인트로 ──────────────────────────────────────────────
if ss.step == "intro":
    ui.header("AI 퀀트 메이커", "말만 하면", "퀀트 전략", "코딩도, 어려운 용어도 몰라도 괜찮아요. 5개 질문에 답하면 AI가 나만의 투자 규칙을 만들고 과거 데이터로 검증까지 해드려요.")
    if st.button("시작하기", key="start"):
        go("interview")
    trackings = list_trackings()
    if trackings:
        with st.expander(f"추적 중인 알고리즘 보기 ({len(trackings)}개)"):
            for t in trackings:
                if st.button(f"{t['nickname']} · {t['started_at']}부터", key=f"open_{t['tracking_id']}"):
                    ss.tracking_id = t["tracking_id"]
                    go("tracking")
    ui.disclaimer()

# ── 2. 인터뷰 ──────────────────────────────────────────────
elif ss.step == "interview":
    ui.header("1단계 · 인터뷰", "당신을", "알려주세요")
    with st.form("interview"):
        answers = {}
        for item in INTERVIEW_QUESTIONS:
            ui.chat_question(item["q"], item.get("hint", ""))
            labels = [o[0] for o in item["options"]]
            if item["key"] == "interests":
                picked = st.multiselect("선택", labels, default=[labels[2]],
                                        key=item["key"], label_visibility="collapsed")
                answers[item["key"]] = [dict(item["options"])[l] for l in picked]
            else:
                picked = st.radio("선택", labels, key=item["key"],
                                  label_visibility="collapsed", horizontal=True)
                answers[item["key"]] = dict(item["options"])[picked]
        if st.form_submit_button("가설 만들기 →"):
            profile = dict(answers)
            profile["is_minor_or_small_account"] = profile["monthly_amount_krw"] <= 100_000
            ss.profile = profile
            go("generating")

# ── 3. 가설 생성 ────────────────────────────────────────────
elif ss.step == "generating":
    ui.header("2단계 · 가설 생성", "AI가 생각하는", "중이에요...")
    with st.spinner("성향에 맞는 투자 가설을 만들고 있어요"):
        md, hyps, warns = generate_hypotheses(ss.profile)
        ss.hypotheses, ss.warnings = hyps, warns
    go("cards")

# ── 4. 가설 카드 ────────────────────────────────────────────
elif ss.step == "cards":
    p = ss.profile
    ui.header(
        "인터뷰 완료 · 가설 3개 생성됨", "당신을 위한", "투자 가설 카드",
        f"월 {p['monthly_amount_krw']//10000}만원 · 목표 연 {p['target_annual_return_pct']}% · {p['horizon_years']}년",
    )
    for w in ss.get("warnings", []):
        st.caption(f"ℹ️ {w}")
    for h in ss.hypotheses:
        ui.hypothesis_card(h)
        if st.button(f"이 규칙으로 검증해보기 ({h.id})", key=f"pick_{h.id}"):
            ss.picked = h
            go("backtest")
    if st.button("← 인터뷰 다시 하기", key="redo", type="secondary"):
        go("interview")
    ui.disclaimer()

# ── 5. 백테스트 결과 ─────────────────────────────────────────
elif ss.step == "backtest":
    h = ss.picked
    monthly = ss.profile["monthly_amount_krw"]
    panel, source = load_panel()
    dates = panel.index.get_level_values("date")
    n_symbols = panel.index.get_level_values("symbol").nunique()
    start_year = dates.min().year
    fx = load_fx() if source == "real" else None
    regime = load_regime()
    with st.spinner("과거 데이터로 검증하는 중..."):
        r = run_backtest(panel, h, monthly_krw=monthly, fx_series=fx, regime_series=regime)

    ui.header("3단계 · 검증 결과", h.nickname, "이렇게 됐을 거예요",
              f"매달 {monthly//10000}만원씩, {start_year}년부터 투자했다면")
    ui.stat_row(r.cagr, r.mdd, len(r.holdings_last))
    st.caption(data_caption(dates, n_symbols, source))
    if r.regime_applied:
        st.caption(f"📉 경기 침체 국면(실업률 기준)으로 판단된 {r.recession_months}개월은 "
                   f"주식을 보유하지 않고 쉬어간 것으로 계산했어요.")
    if source == "real":
        if r.fx_applied:
            st.caption("💱 미국 주식(USD) 가격에 월별 원/달러 환율을 반영해 원화 환산 수익률로 계산했어요.")
        else:
            st.caption("💱 환율 데이터를 찾지 못해 USD 가격을 환전 없이 그대로 사용했어요 (숫자가 실제 원화 수익률과 다를 수 있어요).")

    # 적립식 평가액 곡선 (납입 원금 대비)
    contrib = pd.Series(range(1, len(r.dca_curve) + 1), index=r.dca_curve.index) * monthly
    fig = pgo.Figure()
    fig.add_scatter(x=contrib.index, y=contrib, name="납입 원금",
                    line=dict(color="#9aa0ac", width=2, dash="dot"))
    fig.add_scatter(x=r.dca_curve.index, y=r.dca_curve, name="평가액",
                    line=dict(color="#4f6ef7", width=3),
                    fill="tonexty", fillcolor="rgba(79,110,247,0.08)")
    if r.regime_curve is not None:
        in_rec, start = False, None
        for d, reg in r.regime_curve.items():
            if reg == "Recession" and not in_rec:
                in_rec, start = True, d
            elif reg != "Recession" and in_rec:
                fig.add_vrect(x0=start, x1=d, fillcolor="gray", opacity=0.15, line_width=0)
                in_rec = False
        if in_rec:
            fig.add_vrect(x0=start, x1=r.regime_curve.index[-1], fillcolor="gray", opacity=0.15, line_width=0)
    fig.update_layout(
        template=None, height=280, margin=dict(l=0, r=0, t=8, b=0),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Pretendard Variable, sans-serif", size=12),
        legend=dict(orientation="h", y=1.1, x=0),
        yaxis=dict(gridcolor="rgba(150,150,150,0.15)", tickformat=",.0f"),
        xaxis=dict(gridcolor="rgba(0,0,0,0)"),
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    st.markdown('<div class="card animate-in"><p style="color:var(--text-hi); font-weight:700; margin-bottom:8px;">🤖 AI 선생님의 해석</p><p>'
                + explain_result(h, r, monthly).replace("\n", "<br>")
                + "</p></div>", unsafe_allow_html=True)

    if len(r.holdings_last) > 0:
        ui.section_label("📈 이 규칙이 지금 고른 종목의 실시간 시세")
        st.caption("TradingView 무료 위젯 · 매수 추천이 아닌 시세 참고용")
        for sym, weight in list(r.holdings_last.items())[:5]:
            st.markdown(f"**{sym}** · 비중 {weight:.1f}%")
            tv_components.html(tv.mini_widget_html(sym), height=180)

    if can_track(source):
        st.caption("아래 버튼을 누르면 지금 시점 기준으로 이 규칙이 고른 종목을 기록해두고, "
                   "다음에 다시 열어볼 때마다 실제 시세로 얼마가 됐을지 모의로 보여드려요. 실제 매수는 하지 않습니다.")
        if st.button("이 알고리즘 실시간으로 추적하기 (모의)", key="track"):
            with st.spinner("현재 시점 데이터로 종목을 선정하는 중..."):
                ss.tracking_id = start_tracking(h, monthly, panel, source)
            go("tracking")
    else:
        st.caption("ℹ️ 실시간 추적은 실제 시장 데이터가 연결된 경우에만 가능해요 (지금은 연습용 합성 데이터를 보고 있어요).")

    c1, c2 = st.columns(2)
    with c1:
        if st.button("← 다른 카드 보기", key="back", type="secondary"):
            go("cards")
    with c2:
        if st.button("처음부터", key="restart", type="secondary"):
            ss.clear()
            st.rerun()
    ui.disclaimer()

# ── 6. 실시간 추적 ─────────────────────────────────────────
elif ss.step == "tracking":
    ui.header("모의 추적", "지금까지", "이렇게 됐어요")
    with st.spinner("최신 시세를 불러오는 중..."):
        status = refresh_tracking(ss.tracking_id)
    ui.tracking_card(status)
    if status.fx_applied:
        st.caption("💱 원/달러 환율 변동을 반영한 원화 환산 등락률이에요.")
    else:
        st.caption("💱 환율 조회에 실패해서 USD 등락률을 환전 없이 그대로 썼어요.")

    holdings_sorted = sorted(status.holdings.items(), key=lambda kv: kv[1]["weight_pct"], reverse=True)
    pie_syms = [s for s, h in holdings_sorted if h["weight_pct"] > 0]
    pie_vals = [h["weight_pct"] for s, h in holdings_sorted if h["weight_pct"] > 0]
    if pie_syms:
        pie = pgo.Figure(data=[pgo.Pie(
            labels=pie_syms, values=pie_vals, hole=0.55, sort=False,
            marker=dict(colors=["#4f6ef7", "#7a5cf0", "#9b7cff", "#5f79ff", "#8fa3ff",
                                 "#b3a5ff", "#6d5efc", "#a78bfa"], line=dict(color="#ffffff", width=2)),
            textinfo="label+percent", textfont=dict(size=12, family="Pretendard Variable, sans-serif"),
        )])
        pie.update_layout(
            height=280, margin=dict(l=0, r=0, t=8, b=0), showlegend=False,
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Pretendard Variable, sans-serif", size=12),
        )
        st.plotly_chart(pie, use_container_width=True, config={"displayModeBar": False})

    if len(status.return_curve) >= 2:
        fig = pgo.Figure()
        fig.add_hline(y=0, line=dict(color="#9aa0ac", width=1, dash="dot"))
        fig.add_scatter(x=status.return_curve.index, y=status.return_curve.values,
                        name="등락률", line=dict(color="#4f6ef7", width=3),
                        fill="tozeroy", fillcolor="rgba(79,110,247,0.08)")
        fig.update_layout(
            template=None, height=220, margin=dict(l=0, r=0, t=8, b=0),
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Pretendard Variable, sans-serif", size=12),
            showlegend=False,
            yaxis=dict(gridcolor="rgba(150,150,150,0.15)", ticksuffix="%"),
            xaxis=dict(gridcolor="rgba(0,0,0,0)"),
        )
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    else:
        st.caption("진입 첫날이라 아직 그래프로 보여드릴 시세 흐름이 부족해요. 다음에 다시 열어보시면 곡선이 생겨요.")

    st.caption("⚠️ 진입 후 전체 등락률을 총 납입 가정액에 단순 적용한 근사치입니다. "
               "실제 매달 납입 시점을 반영한 정밀 계산이 아니며, 실제 매수도 하지 않았습니다.")

    c1, c2, c3 = st.columns(3)
    with c1:
        if st.button("다시 불러오기", key="refresh_tracking"):
            st.rerun()
    with c2:
        if st.button("알고리즘 변경", key="change_algo", type="secondary"):
            go("interview")
    with c3:
        if st.button("처음으로", key="tracking_home", type="secondary"):
            ss.step = "intro"
            st.rerun()
    ui.disclaimer()
