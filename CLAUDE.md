# CLAUDE.md

AI 퀀트 메이커 저장소의 작업 규칙입니다. 세션을 시작하면 이 파일과 `로그.md`를 먼저 읽습니다.

## 폴더

폴더마다 하는 일은 하나입니다.

| 폴더 | 하는 일 |
|---|---|
| `api/` | 서버(FastAPI). `app/core`를 부르기만 한다 |
| `app/core/` | 핵심 로직 |
| `app/prompts/` | 앱의 LLM이 실제로 쓰는 프롬프트. 여기가 원본이다 |
| `app/data/`, `app/scripts/` | 데이터와 그것을 만드는 스크립트 |
| `app/tests/` | 백엔드 테스트 |
| `web/` | 화면(Next.js). 고치기 전에 `web/AGENTS.md`를 읽는다 |
| `infra/` | AWS 배포(Terraform, 배포 스크립트) |
| `_보관/` | 지금 쓰지 않는 것. 요청이 없으면 열지 않는다(git 무시) |

루트에는 `README.md`, `CLAUDE.md`, `로그.md`와 설정 파일만 둡니다.

## 규칙

- 커밋과 푸시는 사용자가 하라고 할 때만 한다. 하기 전에 무엇이 들어가는지 보여 준다.
- 저장소에는 코드만 둔다. 논문, 발표 자료, 글, 실험 기록은 저장소 밖에 둔다.
- 파일을 치울 때는 지우지 않고 옮긴다. git이 추적하는 파일은 `git mv`를 쓴다.
- 추측을 사실처럼 쓰지 않는다. 확인하지 못한 것은 "모름"으로 적고 묻는다.
- 비용이 드는 클라우드 작업은 예상 금액을 먼저 알리고 허락받는다. `terraform apply`는 사용자가 직접 한다.
- 키, 계정 정보, 개인 폴더 경로는 추적되는 파일에 적지 않는다. 개인적인 내용은 `로그.md`에 적는다(git 무시).

## 확인

고친 뒤에는 아래를 돌려 깨진 것이 없는지 봅니다.

```bash
npm --prefix web run build

cd app
../.venv/Scripts/python.exe tests/test_backtest.py
../.venv/Scripts/python.exe tests/test_backtest_real.py
../.venv/Scripts/python.exe tests/test_live_tracker.py
```

## 로그

`로그.md`에는 날짜별로 한 일과 남은 일을 적습니다. 최신이 위입니다. 세션을 끝내기 전에 갱신합니다.
