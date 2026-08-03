# FastAPI 백엔드 이미지 — api/main.py가 app/core/*.py를 그대로 재사용하므로(sys.path 삽입),
# 빌드 컨텍스트는 반드시 저장소 루트여야 한다:
#   docker build -f api/Dockerfile -t <repo>:<tag> .
#
# app/data/*.parquet, app/data/factor_recs.json은 .gitignore 대상이라 git checkout만으로는
# 존재하지 않는다 — 로컬에 데이터를 미리 생성해 둔 상태에서 빌드해야 이미지에 포함된다.
# (자세한 내용은 infra/README.md 참고)

FROM python:3.13-slim

WORKDIR /srv

COPY app/requirements.txt ./app/requirements.txt
RUN pip install --no-cache-dir -r app/requirements.txt

COPY api ./api
COPY app/core ./app/core
COPY app/prompts ./app/prompts
COPY app/data ./app/data
COPY app/scripts/test_fmp.py ./app/scripts/test_fmp.py

# live_tracking/은 런타임에 쓰는 데이터라 EFS 마운트 지점으로 쓴다 (infra의 ECS 태스크 정의 참고)
RUN mkdir -p /srv/app/data/live_tracking

EXPOSE 8000
CMD ["python", "-m", "uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
