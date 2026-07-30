# 콜세이프 (CallSafe) — Android

`../frontend`(React 목업)와 같은 디자인을 그대로 이식한 **네이티브 안드로이드 앱**입니다.
전화·문자·스크린샷을 OS 권한으로 직접 감지해서, 최신 기종이 아니어도 동일하게 보호받도록
설계했습니다. 판단 로직(RAG+LLM)은 서버에서 처리하고 클라이언트는 얇게 유지한다는 원칙은
그대로입니다 — 지금은 백엔드가 아직 없어서 각 감지기가 로컬 키워드/번호 매칭으로 임시
동작합니다(코드에 `TODO(backend)`로 표시).

## 구조

```
app/src/main/java/com/callsafe/app/
  MainActivity.kt              런타임 권한 + 콜스크리닝 role 요청, 알림 인텐트 라우팅
  ui/theme/                    frontend/src/app/lib/tokens.ts와 1:1 대응하는 색상·타입 토큰
  ui/components/Shared.kt      버튼·칩·하단 네비게이션 등 공용 컴포저블
  ui/screens/                  7개 화면 (Onboarding/Home/CallWarning/Verdict/Family/History/Settings)
  nav/                         Navigation Compose 라우팅 (웹의 react-router 경로와 동일한 이름)
  data/                        CheckResult 모델, 데모 데이터, 온보딩 상태(SharedPreferences)
  detection/
    CallScreeningRole.kt       ROLE_CALL_SCREENING 요청 (API 29+)
    CallSafeCallScreeningService.kt   전화 수신 시 발신번호 자동 확인
    SmsReceiver.kt              문자 자동 확인
    ScreenshotWatcherService.kt 스크린샷 자동 확인 (온디바이스 OCR, ML Kit 한국어)
```

## 실행 전 알아둘 것

**이 환경에는 JDK/Gradle이 없어서 실제로 빌드해보지 못했습니다.** 코드는 최대한 꼼꼼히
검토했지만, Android Studio에서 열어서 처음 Gradle Sync를 돌릴 때 의존성 버전 충돌 등이
나올 수 있습니다. 열어서 안 되는 부분 있으면 알려주세요.

- Gradle Wrapper의 `gradlew`/`gradlew.bat`/`gradle-wrapper.jar`가 없습니다 — Android
  Studio로 열면 자동으로 맞춰줍니다(또는 시스템에 Gradle이 있으면 `gradle wrapper` 한 번
  실행).
- `minSdk 26`, `compileSdk`/`targetSdk 35`, Kotlin 2.0.20 + Compose(Kotlin 2.0+ 전용
  `org.jetbrains.kotlin.plugin.compose` 플러그인 사용).

## 권한별 실제 동작 범위

| 권한 | 되는 것 | 안 되는 것 |
|---|---|---|
| 전화(ROLE_CALL_SCREENING) | 벨 울리는 순간 발신번호 확인 (API 29+) | API 28 이하에서는 아예 불가 — 문자·스크린샷 감지만 동작 |
| 문자(RECEIVE_SMS/READ_SMS) | 모든 수신 문자 자동 분석 | — |
| 스크린샷(READ_MEDIA_IMAGES) | 새로 저장된 스크린샷만 온디바이스 OCR 후 자동 분석 | 카카오톡 대화 내용 자체를 실시간으로 읽는 건 API가 없어 불가 — 캡처를 유도하는 방식으로 우회 |

## 아직 로컬 placeholder인 부분

`CallSafeCallScreeningService.isFlagged`, `SmsReceiver.classify`,
`ScreenshotWatcherService.classify` 세 곳 모두 실제로는 백엔드의
`/api/check-number`, `/api/analyze-text`(더치트 API + RAG 화이트리스트/사례 판정)를
호출해야 합니다. 지금은 하드코딩된 번호/키워드로만 동작하는 자리표시자입니다.

또한 `SettingsScreen`의 "허용됨" 표시는 실제 OS 권한 상태를 조회하지 않는 정적 UI입니다
— 실제 권한 상태 조회로 교체가 필요합니다.
