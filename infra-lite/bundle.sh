#!/usr/bin/env bash
# 로컬에서 만든 이미지와 Compose 파일을 하나로 묶어 S3 에 올린다. 서버는 켜질 때 이 묶음을 받아 실행한다.
# 사용: ./bundle.sh <버킷 이름>     (terraform output -raw bucket)
set -euo pipefail
cd "$(dirname "$0")"
bucket=${1:?버킷 이름이 필요합니다}
region=${AWS_REGION:-ap-northeast-2}
work=$(mktemp -d)
docker compose -f compose.yml build
docker save aiquant-web:latest aiquant-api:latest | gzip > "$work/images.tar.gz"
# 서버에는 소스가 없으므로 build 블록을 뺀 Compose 파일을 넣는다
awk '/^    build:/{skip=1; next} skip && /^      /{next} {skip=0; print}' compose.yml > "$work/compose.yml"
cp Caddyfile "$work/Caddyfile"
tar -czf "$work/bundle.tar.gz" -C "$work" compose.yml Caddyfile images.tar.gz
ls -lh "$work/bundle.tar.gz"
aws s3 cp "$work/bundle.tar.gz" "s3://$bucket/release/bundle.tar.gz" --region "$region" --no-progress
rm -rf "$work"
