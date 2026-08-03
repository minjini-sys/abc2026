"""가설 카드·통계 등 커스텀 HTML 컴포넌트 (modern-mobile-ui 스킬 준수)."""
import html

import streamlit as st

from core.schema import FACTOR_GLOSSARY, Hypothesis

FIT_META = {
    "best_match": ("나에게 딱 맞음", "best"),
    "safer": ("더 안전하게", "safe"),
    "aggressive": ("공격적 · 참고만", "aggr"),
}


def header(eyebrow: str, title_plain: str, title_grad: str, subtitle: str = ""):
    st.markdown(
        f'<p class="eyebrow animate-in">{html.escape(eyebrow)}</p>'
        f'<h1 class="display animate-in">{html.escape(title_plain)}<br>'
        f'<span class="grad">{html.escape(title_grad)}</span></h1>'
        + (f'<p class="subtitle animate-in">{html.escape(subtitle)}</p>' if subtitle else ""),
        unsafe_allow_html=True,
    )


def section_label(text: str):
    st.markdown(
        f'<p class="eyebrow animate-in" style="margin-top: var(--sp-6);">{html.escape(text)}</p>',
        unsafe_allow_html=True,
    )


def factor_chips(used_factors: dict[str, float]) -> str:
    chips = []
    for key, w in used_factors.items():
        name = FACTOR_GLOSSARY.get(key, (key, 0))[0]
        arrow = "높게" if w > 0 else "낮게"
        mult = f" ×{abs(w):g}" if abs(w) != 1.0 else ""
        chips.append(f'<div class="factor">{html.escape(name)} <b>{arrow}{mult}</b></div>')
    return '<div class="factors">' + "".join(chips) + "</div>"


def hypothesis_card(h: Hypothesis):
    label, css = FIT_META.get(h.fit, ("추천", "best"))
    st.markdown(
        f'''<section class="card animate-in">
  <span class="badge {css}">{label}</span>
  <h3>{html.escape(h.nickname)}</h3>
  <p>{html.escape(h.hypothesis)}</p>
  <p style="color: var(--text-low); font-size: 14px;">💡 {html.escape(h.intuition)}</p>
  {factor_chips(h.used_factors)}
</section>''',
        unsafe_allow_html=True,
    )


def stat_row(cagr: float, mdd: float, n_holdings: int):
    st.markdown(
        f'''<div class="stat-row animate-in">
  <div><b class="{'up' if cagr >= 0 else 'down'}">{'▲' if cagr >= 0 else '▼'} {cagr:.1%}</b><small>과거 연평균</small></div>
  <div><b class="down">▼ {mdd:.1%}</b><small>최대 하락</small></div>
  <div><b>{n_holdings}개</b><small>보유 종목</small></div>
</div>''',
        unsafe_allow_html=True,
    )


def chat_question(q: str, hint: str = ""):
    st.markdown(
        f'<div class="chat-q animate-in">🤖 {html.escape(q)}'
        + (f"<small>{html.escape(hint)}</small>" if hint else "")
        + "</div>",
        unsafe_allow_html=True,
    )


def tracking_card(status) -> None:
    """실시간 추적 현황 카드. status는 core.live_tracker.TrackingStatus."""
    gain = status.estimated_value_krw - status.total_contributed
    sorted_holdings = sorted(status.holdings.items(), key=lambda kv: kv[1]["weight_pct"], reverse=True)
    holdings_rows = "".join(
        f'<div class="factor">{html.escape(sym)} '
        f'<span style="color: var(--text-low);">{h["weight_pct"]:.1f}% · 월 {status.monthly_krw * h["weight_pct"] / 100:,.0f}원</span> '
        f'<b class="{"up" if h["return_pct"] >= 0 else "down"}">{h["return_pct"]:+.1f}%</b></div>'
        for sym, h in sorted_holdings
    )
    warn_html = (
        f'<p style="color: var(--negative); font-size: 13px;">⚠️ {html.escape("; ".join(status.warnings))}</p>'
        if status.warnings else ""
    )
    st.markdown(
        f'''<section class="card animate-in">
  <span class="badge best">모의 추적 중</span>
  <h3>{html.escape(status.nickname)}</h3>
  <p style="color: var(--text-low); font-size: 14px;">{html.escape(status.started_at)}부터 {status.elapsed_days}일째 · 실제 매수는 하지 않았습니다</p>
  <div class="stat-row animate-in">
    <div><b class="{'up' if status.portfolio_return_pct >= 0 else 'down'}">{status.portfolio_return_pct:+.1f}%</b><small>진입 후 등락률(근사)</small></div>
    <div><b>{status.total_contributed:,.0f}원</b><small>납입 가정액</small></div>
    <div><b class="{'up' if gain >= 0 else 'down'}">{gain:+,.0f}원</b><small>평가 손익(근사)</small></div>
  </div>
  <div class="factors">{holdings_rows}</div>
  {warn_html}
</section>''',
        unsafe_allow_html=True,
    )


def disclaimer():
    st.markdown(
        '<div class="disclaimer">⚠️ 이 내용은 교육 목적의 가설이며 투자 권유가 아닙니다. '
        "백테스트 결과가 좋아도 미래 수익을 보장하지 않습니다. 미성년자·소액 투자자는 "
        "모의투자로 먼저 연습해보세요.</div>",
        unsafe_allow_html=True,
    )
