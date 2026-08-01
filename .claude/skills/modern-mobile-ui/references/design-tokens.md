# Design Tokens — 시작점 CSS

모든 HTML/CSS 화면은 이 블록으로 시작한다. Streamlit 주입, React 포팅 시에도 값은 동일하게 유지한다.

```css
:root {
  /* 8pt spacing scale */
  --sp-1: 4px;  --sp-2: 8px;  --sp-3: 12px; --sp-4: 16px;
  --sp-6: 24px; --sp-8: 32px; --sp-12: 48px; --sp-16: 64px;

  /* radius — 딱 3단계 */
  --r-sm: 12px;   /* 입력, 칩, 작은 버튼 */
  --r-md: 16px;   /* 카드, 버튼 */
  --r-lg: 24px;   /* 시트, 플로팅 nav, 히어로 카드 */

  /* typography (Pretendard/Inter) */
  --font: "Pretendard Variable", Pretendard, Inter, -apple-system, sans-serif;
  --text-display: 700 32px/1.2 var(--font);   /* 화면 제목 */
  --text-title:   700 22px/1.3 var(--font);   /* 섹션/카드 제목 */
  --text-body:    400 16px/1.55 var(--font);
  --text-caption: 500 13px/1.4 var(--font);

  /* light mode 시맨틱 색 */
  --surface-0: #f7f8fa;   /* 배경 */
  --surface-1: #ffffff;   /* 카드 */
  --surface-2: #eef0f4;   /* 눌린/보조 표면 */
  --text-hi:   #16181d;
  --text-mid:  #565b66;
  --text-low:  #9aa0ac;
  --accent:      #4f6ef7;                        /* 프로젝트마다 교체 가능 */
  --accent-grad: linear-gradient(140deg, #4f6ef7, #7a5cf0);
  --positive: #16a34a; --negative: #e5484d;

  /* subtle shadow */
  --shadow-card: 0 2px 12px rgb(22 24 29 / 7%);
  --shadow-float: 0 8px 28px rgb(22 24 29 / 12%);  /* floating nav, 모달 */
}

@media (prefers-color-scheme: dark) {
  :root {
    --surface-0: #0f1115; --surface-1: #191c22; --surface-2: #232730;
    --text-hi: #f2f3f5; --text-mid: #aab0bc; --text-low: #6b7280;
    --accent: #7c93ff;
    --accent-grad: linear-gradient(140deg, #5f79ff, #9b7cff);
    /* 다크에서는 그림자 최소화, 표면 밝기로 깊이 표현 */
    --shadow-card: 0 2px 12px rgb(0 0 0 / 35%);
  }
}
```

## 핵심 컴포넌트 골격

### Floating bottom nav
```css
.nav-float {
  position: fixed; left: 50%; transform: translateX(-50%);
  bottom: max(var(--sp-4), env(safe-area-inset-bottom));
  display: flex; gap: var(--sp-2); padding: var(--sp-2);
  background: var(--surface-1); border-radius: var(--r-lg);
  box-shadow: var(--shadow-float);
}
.nav-float button { min-width: 44px; min-height: 44px; border-radius: var(--r-md); }
```

### 카드
```css
.card {
  background: var(--surface-1); border-radius: var(--r-md);
  padding: var(--sp-6); box-shadow: var(--shadow-card);
}
```

### 등장 모션
```css
@keyframes rise { from { opacity: 0; transform: translateY(12px); } to { opacity: 1; transform: none; } }
.animate-in { animation: rise 220ms ease-out both; }
@media (prefers-reduced-motion: reduce) { .animate-in { animation: none; } }
```

### 그라디언트 CTA
```css
.cta {
  background: var(--accent-grad); color: #fff;
  border: 0; border-radius: var(--r-md);
  padding: var(--sp-4) var(--sp-6); font: 700 17px var(--font);
  min-height: 52px;
}
```

## 접근성 최소선

- 본문 대비 4.5:1 (`--text-mid` 이상을 본문에), 13px 미만 텍스트 금지
- `:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }` — 제거 금지
- 상승/하락을 색+부호(▲/▼)로 이중 표기 (색맹 대응, 금융 앱 필수)
