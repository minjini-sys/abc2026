#!/usr/bin/env bash
# ECS api/web 서비스를 켜고 끈다 (desired_count 0<->1). 비용 절감을 위해 안 쓸 때 꺼두는
# 용도 — HANDOFF.md 5절의 명령을 스크립트로 옮긴 것.
#
# 사용법:
#   bash infra/scripts/restart_services.sh up     # api/web 켜기 (RDS/베이스천은 별도 확인)
#   bash infra/scripts/restart_services.sh down    # api/web 끄기 (비용 절감)
#   bash infra/scripts/restart_services.sh status  # 현재 desired/running count 확인
#
# 주의: api는 EFS(live_tracking/) 동시쓰기 문제로 desired_count를 1보다 올리면 안 된다
# (HANDOFF.md 9절 참고 — live_tracking/*.json -> DB 이전 전까지는 유지).

set -euo pipefail

PROJECT_NAME="${PROJECT_NAME:-aiquantmaker}"
AWS_REGION="${AWS_REGION:-ap-northeast-2}"
CLUSTER="${PROJECT_NAME}-cluster"
BASTION_INSTANCE_ID="${BASTION_INSTANCE_ID:-i-067dcf94a321fa716}"
DB_INSTANCE_ID="${DB_INSTANCE_ID:-${PROJECT_NAME}-db}"

action="${1:-status}"

status() {
  echo "== ECS 서비스 =="
  aws ecs describe-services --cluster "$CLUSTER" \
    --services "${PROJECT_NAME}-api" "${PROJECT_NAME}-web" \
    --region "$AWS_REGION" \
    --query 'services[].{name:serviceName,desired:desiredCount,running:runningCount}' \
    --output table
  echo "== RDS =="
  aws rds describe-db-instances --db-instance-identifier "$DB_INSTANCE_ID" \
    --region "$AWS_REGION" --query 'DBInstances[0].DBInstanceStatus' --output text
  echo "== 베이스천 =="
  aws ec2 describe-instances --instance-ids "$BASTION_INSTANCE_ID" \
    --region "$AWS_REGION" --query 'Reservations[0].Instances[0].State.Name' --output text
}

up() {
  aws ecs update-service --cluster "$CLUSTER" --service "${PROJECT_NAME}-api" \
    --desired-count 1 --region "$AWS_REGION" >/dev/null
  aws ecs update-service --cluster "$CLUSTER" --service "${PROJECT_NAME}-web" \
    --desired-count 1 --region "$AWS_REGION" >/dev/null
  echo "api/web desired_count -> 1. RDS/베이스천이 꺼져 있으면 아래도 실행:"
  echo "  aws rds start-db-instance --db-instance-identifier $DB_INSTANCE_ID --region $AWS_REGION"
  echo "  aws ec2 start-instances --instance-ids $BASTION_INSTANCE_ID --region $AWS_REGION"
}

down() {
  aws ecs update-service --cluster "$CLUSTER" --service "${PROJECT_NAME}-api" \
    --desired-count 0 --region "$AWS_REGION" >/dev/null
  aws ecs update-service --cluster "$CLUSTER" --service "${PROJECT_NAME}-web" \
    --desired-count 0 --region "$AWS_REGION" >/dev/null
  echo "api/web desired_count -> 0."
}

case "$action" in
  up) up ;;
  down) down ;;
  status) status ;;
  *) echo "usage: $0 {up|down|status}" >&2; exit 1 ;;
esac
