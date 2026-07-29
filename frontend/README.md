# 콜세이프 (CallSafe) — Frontend

한신대 ABC 해커톤 2026 · 지정공모(포용적 AI) 출품작.

전화·문자·스크린샷을 자동으로 확인해, 최신 기종이 아니어도 보이스피싱으로부터
지켜주는 앱의 프론트엔드입니다. 판단 로직은 서버(추후 구현)에서 처리하고,
클라이언트는 얇게 유지합니다.

## 구조

```
src/app/
  lib/tokens.ts          브랜드 팔레트 + 시맨틱(위험/주의/안전) 컬러 토큰
  components/shared.tsx  StatusBar, NavBar, Chip, Btn 등 공용 UI
  screens/
    Onboarding.tsx       권한 요청 3단계
    Home.tsx             홈 대시보드
    CallWarning.tsx      의심 전화 수신 경고 (+ 녹음 데모 플로우)
    Verdict.tsx          판정 결과 (위험/주의/안전 공용)
    Family.tsx           가족 보호자 연결
    History.tsx          확인 기록
    Settings.tsx         권한 상태 + 앱 정보
    Gallery.tsx           /gallery — 6개 화면을 폰 프레임으로 나란히 보여주는
                           디자인 레퍼런스용 정적 갤러리 (실제 앱 플로우 아님)
  App.tsx                라우팅
```

원본 Figma Make 목업(`ATTRIBUTIONS.md`, `guidelines/`)은 그대로 남겨뒀습니다.

## 실행

```bash
npm install
npm run dev
```

`/` 는 최초 실행 시 `/onboarding` 으로, 이후에는 `/home` 으로 리다이렉트됩니다
(로컬스토리지의 `callsafe-onboarded` 플래그 기준). 홈 화면의 "데모: 의심 전화
받아보기" 버튼으로 전화 경고 → 판정 결과 플로우를 실제 백엔드 없이도 확인할
수 있습니다.

## 아직 없는 것

- 백엔드(RAG·tool calling·더치트 API 연동) — 다음 단계
- 실제 안드로이드 네이티브 리스너(SMS/CallScreeningService/스크린샷 감시) —
  지금은 전부 프론트엔드 데모/시뮬레이션입니다.
