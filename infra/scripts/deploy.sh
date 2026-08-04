#!/usr/bin/env bash
# 로컬 데이터/코드를 기준으로 이미지를 빌드해 ECR에 올리고 ECS 서비스를 새 이미지로 재배포한다.
#
# 전제:
#   - infra/에서 terraform apply가 이미 한 번 성공해서 ECR 리포지토리·ECS 클러스터·서비스가 존재
#   - Docker Desktop이 켜져 있음
#   - AWS CLI에 자격증명이 설정돼 있음 (aws configure), infra/terraform.tfvars의 리전과 일치
#   - 저장소 루트에서 실행 (예: bash infra/scripts/deploy.sh)
#
# app/data/*.parquet, app/data/factor_recs.json은 git에 없다(.gitignore 대상) — 이 스크립트는
# "지금 로컬에 있는 데이터"를 이미지에 그대로 굽는다. 데이터를 새로 받았으면(fetch_fmp.py 등)
# 다시 이 스크립트를 돌려야 배포판에 반영된다.

set -euo pipefail
cd "$(dirname "$0")/../.."

PROJECT_NAME="${PROJECT_NAME:-aiquantmaker}"
AWS_REGION="${AWS_REGION:-ap-northeast-2}"
API_BASE_URL="${API_BASE_URL:-https://api.aiquantmaker.p-e.kr}"

ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
REGISTRY="${ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com"

echo "== ECR 로그인 =="
aws ecr get-login-password --region "$AWS_REGION" | docker login --username AWS --password-stdin "$REGISTRY"

echo "== api 이미지 빌드 =="
docker build -f api/Dockerfile -t "${REGISTRY}/${PROJECT_NAME}-api:latest" .

echo "== web 이미지 빌드 (NEXT_PUBLIC_API_BASE=${API_BASE_URL}) =="
docker build -f web/Dockerfile --build-arg NEXT_PUBLIC_API_BASE="$API_BASE_URL" -t "${REGISTRY}/${PROJECT_NAME}-web:latest" web

echo "== push =="
docker push "${REGISTRY}/${PROJECT_NAME}-api:latest"
docker push "${REGISTRY}/${PROJECT_NAME}-web:latest"

echo "== ECS 서비스 강제 재배포 (새 latest 이미지를 다시 당겨오게) =="
aws ecs update-service --region "$AWS_REGION" --cluster "${PROJECT_NAME}-cluster" --service "${PROJECT_NAME}-api" --force-new-deployment >/dev/null
aws ecs update-service --region "$AWS_REGION" --cluster "${PROJECT_NAME}-cluster" --service "${PROJECT_NAME}-web" --force-new-deployment >/dev/null

echo "완료. ECS 콘솔이나 'aws ecs describe-services'로 새 태스크가 healthy로 뜨는지 확인하세요."
