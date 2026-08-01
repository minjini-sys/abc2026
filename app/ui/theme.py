"""modern-mobile-ui 스킬의 디자인 토큰을 Streamlit에 주입한다."""
import streamlit as st

TOKENS_CSS = """
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<style>
:root {
  --sp-1: 4px;  --sp-2: 8px;  --sp-3: 12px; --sp-4: 16px;
  --sp-6: 24px; --sp-8: 32px; --sp-12: 48px;
  --r-sm: 12px; --r-md: 16px; --r-lg: 24px;
  --font: "Pretendard Variable", Pretendard, Inter, -apple-system, sans-serif;
  --surface-0: #f7f8fa; --surface-1: #ffffff; --surface-2: #eef0f4;
  --text-hi: #16181d; --text-mid: #565b66; --text-low: #9aa0ac;
  --accent: #4f6ef7;
  --accent-grad: linear-gradient(140deg, #4f6ef7, #7a5cf0);
  --positive: #16a34a; --negative: #e5484d;
  --shadow-card: 0 2px 12px rgb(22 24 29 / 7%);
  --shadow-float: 0 8px 28px rgb(22 24 29 / 12%);
}
@media (prefers-color-scheme: dark) {
  :root {
    --surface-0: #0f1115; --surface-1: #191c22; --surface-2: #232730;
    --text-hi: #f2f3f5; --text-mid: #aab0bc; --text-low: #6b7280;
    --accent: #7c93ff;
    --accent-grad: linear-gradient(140deg, #5f79ff, #9b7cff);
    --shadow-card: 0 2px 12px rgb(0 0 0 / 35%);
    --shadow-float: 0 8px 28px rgb(0 0 0 / 45%);
  }
  .stApp { background: var(--surface-0); }
}

#MainMenu, footer, header { visibility: hidden; }
.stApp { background: var(--surface-0); }
.block-container { padding: 24px 16px 96px; max-width: 480px; }
html, body, .stApp, .stMarkdown, [class*="css"] { font-family: var(--font); color: var(--text-hi); }

@keyframes rise { from { opacity: 0; transform: translateY(12px); } to { opacity: 1; transform: none; } }
.animate-in { animation: rise 240ms ease-out both; }
@media (prefers-reduced-motion: reduce) { .animate-in { animation: none; } }

.eyebrow { font: 500 13px/1.4 var(--font); color: var(--text-low); margin-bottom: var(--sp-1); }
.display { font: 700 32px/1.2 var(--font); letter-spacing: -0.5px; color: var(--text-hi); }
.display .grad {
  background: var(--accent-grad);
  -webkit-background-clip: text; background-clip: text; color: transparent;
}
.subtitle { font: 400 16px/1.55 var(--font); color: var(--text-mid); margin: var(--sp-3) 0 var(--sp-6); }

.chat-q {
  background: var(--surface-2); border-radius: var(--r-lg) var(--r-lg) var(--r-lg) var(--r-sm);
  padding: var(--sp-4); margin: var(--sp-2) 0 var(--sp-4);
  font: 400 16px/1.5 var(--font); color: var(--text-hi);
}
.chat-q small { color: var(--text-low); display: block; margin-top: var(--sp-1); }

.card {
  background: var(--surface-1); border-radius: var(--r-md);
  padding: var(--sp-6); box-shadow: var(--shadow-card);
  margin-bottom: var(--sp-4);
}
.badge {
  display: inline-block; font: 500 13px/1.4 var(--font);
  padding: var(--sp-1) var(--sp-3); border-radius: var(--r-sm);
}
.badge.best { color: var(--accent); background: color-mix(in srgb, var(--accent) 12%, transparent); }
.badge.safe { color: var(--positive); background: color-mix(in srgb, var(--positive) 12%, transparent); }
.badge.aggr { color: var(--negative); background: color-mix(in srgb, var(--negative) 12%, transparent); }
.card h3 { font: 700 22px/1.3 var(--font); margin: var(--sp-3) 0 var(--sp-2); letter-spacing: -0.3px; color: var(--text-hi); }
.card p { font: 400 15px/1.55 var(--font); color: var(--text-mid); margin: 0 0 var(--sp-2); }
.factors { display: flex; flex-wrap: wrap; gap: var(--sp-2); margin-top: var(--sp-3); }
.factor {
  font: 500 13px/1.4 var(--font); color: var(--text-mid);
  background: var(--surface-2); border-radius: var(--r-sm);
  padding: var(--sp-2) var(--sp-3);
}
.factor b { color: var(--text-hi); }

.stat-row { display: flex; gap: var(--sp-6); margin: var(--sp-4) 0; }
.stat-row b { font: 700 26px/1.2 var(--font); display: block; }
.stat-row small { font: 500 13px/1.4 var(--font); color: var(--text-low); }
.up { color: var(--positive); } .down { color: var(--negative); }

.stButton > button, .stFormSubmitButton > button {
  border-radius: var(--r-md); min-height: 48px; width: 100%;
  font: 700 16px var(--font); border: 0;
  background: var(--accent-grad); color: #fff;
  transition: transform 150ms ease-out, box-shadow 150ms ease-out;
}
.stButton > button:hover { transform: translateY(-1px); box-shadow: var(--shadow-float); color: #fff; }
.stButton > button:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
button[kind="secondary"] {
  background: var(--surface-1) !important; color: var(--text-hi) !important;
  box-shadow: var(--shadow-card);
}

.stRadio > label, .stMultiSelect > label { font: 500 15px var(--font); color: var(--text-hi); }
.disclaimer {
  font: 400 13px/1.5 var(--font); color: var(--text-low);
  background: var(--surface-2); border-radius: var(--r-sm);
  padding: var(--sp-3) var(--sp-4); margin-top: var(--sp-6);
}
</style>
"""


def inject():
    # 마크다운 파서가 <style> 내부 빈 줄에서 HTML 블록을 끊으므로 빈 줄 제거 후 주입
    css = "\n".join(line for line in TOKENS_CSS.splitlines() if line.strip())
    st.markdown(css, unsafe_allow_html=True)
