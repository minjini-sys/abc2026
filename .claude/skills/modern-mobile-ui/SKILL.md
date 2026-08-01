---
name: modern-mobile-ui
description: 최신 모바일 UI 트렌드를 적용해 화면·컴포넌트를 만드는 스킬. UI, 화면, 페이지, 컴포넌트, 프론트엔드, 프로토타입, 목업, 데모 화면, 랜딩, 대시보드, Streamlit/React/HTML 화면을 만들거나 스타일을 다듬는 모든 작업에서 반드시 이 스킬을 사용할 것 — 사용자가 "예쁘게", "디자인", "UI"를 언급하지 않아도 화면을 그리는 작업이면 사용한다. 오래된 Bootstrap 스타일과 Material UI 기본 스타일을 쓰지 않기 위한 가드레일 포함.
---

# Modern Mobile UI

해커톤 심사는 첫 화면 3초에 절반이 결정된다. 이 스킬은 모든 화면 작업에 일관된 최신 모바일 디자인 언어를 강제한다.

## 새 컴포넌트를 만들기 전: 최신 패턴 검색

새로운 화면/컴포넌트 유형을 처음 만들 때는 **코드를 쓰기 전에 최신 패턴을 검색**한다 (WebSearch/WebFetch 사용 가능할 때):

- 검색 예: `site:mobbin.com onboarding chat interview`, `21st.dev card carousel`, `dribbble fintech portfolio card 2026`, `shadcn/ui chart`
- 참고 서열: **Apple HIG · Material Design 3** (원칙) → **shadcn/ui · 21st.dev** (구현 패턴) → **Mobbin · Dribbble · Awwwards** (시각 트렌드)
- 검색이 불가능한 환경이면 `references/design-tokens.md`의 기본 패턴으로 진행하고, 그 사실을 언급한다.

검색으로 얻은 것은 "복사"가 아니라 "구조"다: 레이아웃 골격, 위계, 인터랙션 아이디어만 가져오고 토큰(색·간격·radius)은 아래 시스템을 따른다.

## 불변 규칙 (모든 화면에 적용)

1. **8pt spacing** — 모든 여백·크기는 4/8/12/16/24/32/48/64px 스케일에서만 고른다. 홀수 픽셀 금지.
2. **Consistent radius** — radius 토큰은 딱 3단계(예: 12/16/24px)만 정의하고 전 화면에서 재사용한다. 버튼 따로 카드 따로 임의 값 금지.
3. **Floating bottom nav** — 모바일 내비게이션은 화면 하단에서 띄운(마진+radius+그림자) 형태. 가장자리에 붙는 풀폭 탭바 금지.
4. **Large typography** — 화면 제목은 28~34px/bold부터 시작. 위계는 크기+굵기로 만들고, 색으로만 구분하지 않는다.
5. **Modern gradients** — 단색 대신 은은한 2색 그라디언트(유사 색상 계열, 각도 120~160°)를 히어로·CTA·차트 강조에 사용. 무지개·고채도 대비 그라디언트 금지.
6. **Subtle shadows** — 그림자는 낮은 불투명도(6~12%)·큰 blur·작은 y-offset. 진한 테두리성 그림자 금지. 다크모드에서는 그림자 대신 표면 밝기 단계로 깊이 표현.
7. **Motion** — 등장(fade+slide 8~16px), 상태 변화(150~250ms ease-out), 숫자 카운트업. `prefers-reduced-motion` 존중.
8. **Dark/Light mode** — 모든 색은 시맨틱 토큰(surface/text/accent)으로 정의해 두 모드를 동시 지원. 하드코딩 hex를 컴포넌트에 직접 쓰지 않는다.
9. **Accessibility** — 텍스트 대비 4.5:1 이상, 터치 타깃 44×44px 이상, 포커스 링 제거 금지, 이미지 alt, 색상만으로 정보 전달 금지. 이 항목은 트렌드보다 우선한다.

## 금지 사항 (발견 즉시 고칠 것)

- **Bootstrap 스타일 금지**: `btn btn-primary` 파란 버튼, 12컬럼 그리드 티가 나는 레이아웃, 기본 폼 스타일, jumbotron식 히어로.
- **Material UI 기본값 금지**: MUI 기본 보라/파랑 팔레트, 기본 elevation 카드, 리플 그대로 노출. MUI를 쓰더라도 반드시 테마 오버라이드.
- 시스템 기본 폰트 스택 그대로 두기 금지 — Pretendard(한글) 또는 Inter 계열을 명시한다.

## 프레임워크별 적용

- **HTML/CSS/JS (데모·목업)**: `references/design-tokens.md`의 CSS 변수 블록을 그대로 시작점으로 사용.
- **Streamlit**: 기본 위젯 스타일에 의존하지 말 것. `st.markdown(unsafe_allow_html=True)`로 토큰 CSS를 주입하고, 카드·가설 카드·nav는 커스텀 HTML 컴포넌트로 렌더. 상세 레시피는 `references/streamlit-recipes.md`.
- **React**: shadcn/ui 패턴(합성 가능한 작은 컴포넌트 + Tailwind 토큰)을 기본으로. Tailwind config에 8pt 스케일과 radius 3단계를 정의.

## 자기 검증 체크리스트 (화면 완성 후)

- [ ] 모든 여백이 8pt 스케일인가?
- [ ] radius가 3단계 토큰만 쓰였는가?
- [ ] 다크/라이트 둘 다 렌더해봤는가?
- [ ] 제목이 충분히 큰가 (28px+)?
- [ ] 그림자가 소리 없이 깔려 있는가 (진한 테두리 아님)?
- [ ] 버튼/링크 터치 타깃 44px 이상인가?
- [ ] Bootstrap/MUI 기본값 흔적이 없는가?
