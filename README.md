# AI 퀀트 메이커

투자 초보자가 쉬운 질문에 답하면 AI가 투자 가설을 만들고, 과거 데이터로 검증해 보여 주는 서비스입니다.
2026 한신 ABC캠프 해커톤(지정공모: 포용적 AI) 출품작입니다.

## 폴더

| 폴더 | 하는 일 |
|---|---|
| `api/` | 서버(FastAPI). 화면의 요청을 받아 `app/core`를 부른다 |
| `app/` | 핵심 로직(인터뷰, 백테스트, 팩터 분석), LLM 프롬프트, 데이터, 테스트 |
| `web/` | 화면(Next.js) |
| `infra/` | AWS 배포(Terraform, 배포 스크립트). 설명은 `infra/README.md` |

## 실행

저장소 맨 위에서 실행합니다.

```bash
# 화면 (3000번)
npm --prefix web run dev

# 서버 (8000번)
.venv/Scripts/python.exe -m uvicorn api.main:app --port 8000
```

## 확인

```bash
# 화면 빌드
npm --prefix web run build

# 백엔드 테스트 (app 폴더에서)
cd app
../.venv/Scripts/python.exe tests/test_backtest.py
../.venv/Scripts/python.exe tests/test_backtest_real.py
../.venv/Scripts/python.exe tests/test_live_tracker.py
```

## 문서

- 작업 규칙: `CLAUDE.md`
- 이 저장소에는 코드만 둡니다. 논문, 발표 자료, 글은 저장소 밖에서 관리합니다.
