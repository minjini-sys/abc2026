# AI 퀀트 메이커 — AWS 배포 (Terraform)

이 디렉터리는 `web/`(Next.js)와 `api/`(FastAPI, `app/core/*.py` 그대로 재사용)를 AWS에
ECS Fargate + ALB + Route53 + ACM으로 배포하는 Terraform 코드다.

## 배포 상태

`terraform apply`를 통해 AWS 인프라를 프로비저닝하고, 웹·API 컨테이너를 ECS Fargate에
배포하여 엔드투엔드 시연까지 완료했다. 배포 과정에서 네트워크 라우팅, 보안그룹, 데이터베이스
연결, EFS 영속 스토리지, Secrets Manager의 시크릿 주입과 서비스 간 연동을 확인했다.

NAT Gateway, ALB, Fargate, RDS, EFS 등은 지속적으로 비용이 발생하므로 시연 이후에는 필요에 따라
리소스를 중지하거나 `terraform destroy`로 제거한다. 아래 절차는 환경을 다시 배포할 때 사용한다.

## 구성

```
infra/
  providers.tf   AWS provider, 로컬 state (기본값)
  variables.tf   프로젝트명·리전·도메인·API 키 등
  network.tf     VPC, public/private 서브넷 2개 AZ, NAT Gateway 1개, 보안그룹
  ecr.tf         web/api 컨테이너 이미지 저장소
  secrets.tf     Secrets Manager — FMP/FRED/Anthropic 키
  dns.tf         Route53 hosted zone, (선택)도메인 등록, ACM 인증서
  alb.tf         ALB — HTTPS, host-header로 api.<domain> 라우팅
  efs.tf         live_tracking/*.json 영속화용 EFS
  ecs.tf         ECS 클러스터, 태스크 정의 2개(web/api), 서비스 2개
  outputs.tf
  terraform.tfvars.example   여기를 복사해서 terraform.tfvars로 실제 값 채우기
  scripts/deploy.sh          이미지 빌드 → ECR push → ECS 재배포
```

## 배포 순서

### 1. 사전 준비
- AWS 계정 + 결제수단 등록 (없으면 이 전부가 불가능)
- IAM 사용자 또는 role에 `aws configure`로 자격증명 설정 (VPC/ECS/ECR/Route53/ACM/
  SecretsManager/EFS/IAM 권한이 있는 관리자 계정으로 우선 시작하고, 나중에 최소권한으로 좁히는 걸 권장)
- Docker Desktop 설치·실행
- Terraform >= 1.7 설치 (이미 로컬에 1.15.8 있음)

### 2. 도메인
`AIQuantMaker`로 도메인을 살 건데, 정확한 TLD(.com/.ai/.app 등)는 아직 안 정했다면 지금
정해야 한다. 두 가지 경로가 있다:

- **(A) Route53으로 직접 구매** — `terraform.tfvars`에서 `manage_domain_registration = true`로
  바꾸고 `registrant_contact`에 실제 본인 정보를 채운다. `apply`하는 즉시 도메인 구매가
  실행되고 AWS 계정에 청구된다 — 이건 나(Claude)는 절대 대신 실행하지 않는다, 반드시 본인이
  `terraform apply`를 직접 돌려야 한다.
- **(B) 다른 등록기관(가비아, Namecheap 등)에서 이미 구매/구매 예정** — `manage_domain_registration`
  기본값 `false`를 유지한다. `apply` 후 나오는 `name_servers` output 4개를 그 등록기관 콘솔의
  네임서버란에 입력하면 이 인프라로 연결된다 (전파에 몇 시간 걸릴 수 있음).

### 3. tfvars 채우기
```bash
cd infra
cp terraform.tfvars.example terraform.tfvars
# terraform.tfvars를 열어 도메인, FMP/FRED/ANTHROPIC 키를 채운다 (이 파일은 git에 안 올라감)
```

### 4. 검토 후 적용 — **직접 실행할 것**
```bash
terraform init
terraform plan    # 뭐가 만들어지는지 꼭 읽어보고
terraform apply   # 여기서부터 실제 과금 시작
```

### 5. 이미지 빌드 & 배포
```bash
bash infra/scripts/deploy.sh
```
`app/data/*.parquet`는 git에 없는 로컬 전용 파일이라, 이 스크립트는 **지금 로컬에 있는 데이터
그대로**를 이미지에 굽는다. 데이터를 새로 받으면(`fetch_fmp.py` 재실행 등) 다시 이 스크립트를
돌려야 배포판에 반영된다.

## 알려진 제약 (다음 단계인 로그인/DB 작업 전까지)

- **API 태스크는 반드시 1개(`api_desired_count = 1`)로 유지.** 실시간 추적 기록이 아직
  파일 기반(EFS 위 JSON)이라 여러 태스크가 동시에 같은 파일을 쓰면 꼬일 수 있다. 로그인
  붙이면서 실제 DB(RDS/DynamoDB)로 옮기는 게 맞는 다음 작업이다.
- **RDS(Postgres, db.t4g.micro)를 추가했다** — 로그인 사용자 + "누구의 추적인지" 매핑만
  저장한다. 추적 자체의 시세/보유종목 데이터는 여전히 EFS 위 JSON 파일이다(위 항목 참고).
- **비용 발생 리소스**: NAT Gateway(시간당 + 트래픽), ALB(시간당 + LCU), Fargate 태스크
  2개(vCPU/메모리 시간당), EFS(저장용량), Route53 hosted zone(월 $0.50), 도메인 등록(연 단위).
  안 쓸 때는 `terraform destroy`로 내리는 걸 고려할 것 (도메인 등록 리소스는 destroy해도
  도메인 소유권 자체가 사라지진 않는다 — Route53 쪽 연결만 해제됨).
