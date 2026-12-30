# infra-lite: 서버 한 대 구성

기존 `infra/`(Fargate + ALB + NAT Gateway + RDS + bastion + EFS)를 대신하는 작은 구성이다.
시연처럼 동시 사용자가 10명 안팎이고 몇 분 멈춰도 되는 경우를 위한 것이다.

| 항목 | 구성 |
|---|---|
| 서버 | EC2 1대, Auto Scaling 그룹(0~1대), 퍼블릭 서브넷, Elastic IP |
| 실행 | Docker Compose: caddy, web, api |
| 주소 분기·HTTPS | Caddy (`/api/*` 는 api, 나머지는 web) |
| DB | SQLite 파일 (`state/db/app.db`) |
| 백업 | 5분마다, 그리고 정상 종료 직전에 S3 로 복사. 새 서버는 켜질 때 복원 |
| 방화벽 | 보안 그룹: 80, 443 만 허용 |
| 관리 접속 | SSM Session Manager (SSH 포트 없음) |

## 로컬에서 띄우기

```bash
cp .env.example .env        # JWT_SECRET 을 채운다
docker compose -f compose.yml -f compose.local.yml up -d --build
# http://localhost:8080
```

api 이미지는 `app/data/` 의 데이터 파일(`*.parquet`, `factor_recs.json`)이 있어야 빌드된다.

## AWS 에 띄우기 (요금이 발생한다)

```bash
cd terraform
terraform init
terraform apply -var desired_capacity=0     # 서버 없이 네트워크·버킷·고정 IP 만 만든다
../bundle.sh "$(terraform output -raw bucket)"   # 이미지 묶음을 올린다
terraform apply -var desired_capacity=1     # 서버를 켠다
terraform output public_ip
```

끄고 켜기는 `terraform output turn_off`, `turn_on` 이 알려 주는 명령으로 한다.
전부 지울 때는 `terraform destroy`. 꺼 둔 동안에도 Elastic IP 와 S3 보관 요금은 나간다.

## 알아 둘 점

- 서버가 한 대라서 서버가 죽으면 새 서버가 뜰 때까지 서비스가 멈춘다.
- 마지막 백업 이후의 데이터는 서버가 갑자기 죽으면 사라진다.
- SQLite 는 동시에 쓰는 요청이 많으면 느려진다.
- 부하 실험 스크립트는 `loadtest/` 에 있다.
