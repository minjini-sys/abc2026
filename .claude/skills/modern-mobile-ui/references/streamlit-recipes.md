# Streamlit에서 최신 모바일 UI 내기

Streamlit 기본 룩은 심사에서 감점 요인이다. 아래 순서로 덮어쓴다.

## 1. 토큰 CSS 전역 주입 (앱 시작 시 1회)

```python
import streamlit as st

def inject_design_system():
    st.markdown("""
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
    <style>
    /* design-tokens.md의 :root 블록을 여기에 붙여넣기 */

    /* Streamlit 기본 UI 정리 */
    #MainMenu, footer, header { visibility: hidden; }
    .block-container { padding: 16px 16px 120px; max-width: 480px; }  /* 모바일 프레임, 하단은 nav 공간 */
    html, body, [class*="css"] { font-family: var(--font); }

    /* 기본 버튼 → 토큰 버튼 */
    .stButton > button {
        border-radius: var(--r-md); min-height: 48px;
        font-weight: 700; border: 0;
        background: var(--accent-grad); color: #fff;
    }
    .stChatMessage { border-radius: var(--r-md); }
    </style>
    """, unsafe_allow_html=True)
```

## 2. 카드·커스텀 컴포넌트는 HTML로 렌더

`st.container` + 기본 위젯 조합으로 카드를 흉내내지 말고, 통째로 HTML 문자열을 만든다:

```python
def hypothesis_card(nickname, hypothesis, factors_html, fit_label, fit_color):
    st.markdown(f"""
    <div class="card animate-in" style="margin-bottom: var(--sp-4);">
      <span style="font: var(--text-caption); color: {fit_color};
                   background: color-mix(in srgb, {fit_color} 12%, transparent);
                   padding: var(--sp-1) var(--sp-3); border-radius: var(--r-sm);">{fit_label}</span>
      <h3 style="font: var(--text-title); margin: var(--sp-3) 0 var(--sp-2);">{nickname}</h3>
      <p style="font: var(--text-body); color: var(--text-mid);">{hypothesis}</p>
      {factors_html}
    </div>
    """, unsafe_allow_html=True)
```

선택 동작이 필요하면 카드 바로 아래 `st.button`을 두되 버튼 스타일은 이미 전역 오버라이드됨.

## 3. 차트도 토큰을 따른다

- plotly: `template=None`, 배경 투명(`paper_bgcolor="rgba(0,0,0,0)"`), 라인 색은 `--accent` 값, 그리드는 8% 불투명도.
- 수익 곡선 아래에 그라디언트 fill (`fill='tozeroy'`, 낮은 알파).
- 상승=`--positive`+▲, 하락=`--negative`+▼ 이중 표기.

## 4. 흔한 함정

- `st.metric` 기본 스타일 그대로 쓰지 않기 — 카드 HTML 안에 큰 숫자(28px+)로 직접 렌더.
- 사이드바 사용 금지(모바일 데모에서 어색함) — 플로팅 nav 또는 상단 세그먼트로 대체.
- 다크모드: Streamlit 테마 대신 `prefers-color-scheme` CSS가 처리하므로 `.streamlit/config.toml`의 `base`는 "light"로 고정하고 색은 전부 CSS 변수로.
