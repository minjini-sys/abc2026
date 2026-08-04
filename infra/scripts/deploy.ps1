# 로컬 데이터/코드를 기준으로 이미지를 빌드해 ECR에 올리고 ECS 서비스를 새 이미지로 재배포한다.
# deploy.sh의 PowerShell 버전 — Windows에서 bash가 WSL로 연결돼 안 될 때 이걸 쓴다.
#
# 전제:
#   - infra/에서 terraform apply가 이미 한 번 성공해서 ECR 리포지토리·ECS 클러스터·서비스가 존재
#   - Docker Desktop이 켜져 있음
#   - AWS CLI에 자격증명이 설정돼 있음 (aws configure), infra/terraform.tfvars의 리전과 일치
#   - 저장소 루트에서 실행: powershell -File infra/scripts/deploy.ps1
#
# app/data/*.parquet, app/data/factor_recs.json은 git에 없다(.gitignore 대상) — 이 스크립트는
# "지금 로컬에 있는 데이터"를 이미지에 그대로 굽는다. 데이터를 새로 받았으면(fetch_fmp.py 등)
# 다시 이 스크립트를 돌려야 배포판에 반영된다.

$ErrorActionPreference = "Stop"

$ProjectName = if ($env:PROJECT_NAME) { $env:PROJECT_NAME } else { "aiquantmaker" }
$AwsRegion   = if ($env:AWS_REGION)   { $env:AWS_REGION }   else { "ap-northeast-2" }
$ApiBaseUrl  = if ($env:API_BASE_URL) { $env:API_BASE_URL } else { "https://api.aiquantmaker.p-e.kr" }

Set-Location (Join-Path $PSScriptRoot "..\..")

$AccountId = aws sts get-caller-identity --query Account --output text
$Registry = "$AccountId.dkr.ecr.$AwsRegion.amazonaws.com"

Write-Host "== ECR 로그인 =="
aws ecr get-login-password --region $AwsRegion | docker login --username AWS --password-stdin $Registry

Write-Host "== api 이미지 빌드 =="
docker build -f api/Dockerfile -t "$Registry/$ProjectName-api:latest" .

Write-Host "== web 이미지 빌드 (NEXT_PUBLIC_API_BASE=$ApiBaseUrl) =="
docker build -f web/Dockerfile --build-arg "NEXT_PUBLIC_API_BASE=$ApiBaseUrl" -t "$Registry/$ProjectName-web:latest" web

Write-Host "== push =="
docker push "$Registry/$ProjectName-api:latest"
docker push "$Registry/$ProjectName-web:latest"

Write-Host "== ECS 서비스 강제 재배포 (새 latest 이미지를 다시 당겨오게) =="
aws ecs update-service --region $AwsRegion --cluster "$ProjectName-cluster" --service "$ProjectName-api" --force-new-deployment | Out-Null
aws ecs update-service --region $AwsRegion --cluster "$ProjectName-cluster" --service "$ProjectName-web" --force-new-deployment | Out-Null

Write-Host "완료. ECS 콘솔이나 'aws ecs describe-services'로 새 태스크가 healthy로 뜨는지 확인하세요."
