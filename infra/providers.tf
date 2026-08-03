terraform {
  required_version = ">= 1.7"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
    random = {
      source  = "hashicorp/random"
      version = "~> 3.6"
    }
  }

  # 기본은 로컬 state다 (별도 S3 버킷/DynamoDB 락 테이블을 먼저 만들어야 하는 닭-달걀 문제를
  # 피하기 위해). 혼자 쓰는 프로젝트에서 벗어나 팀/여러 컴퓨터에서 apply하게 되면 아래 주석을
  # 풀고 S3 backend로 옮기는 걸 권장한다.
  #
  # backend "s3" {
  #   bucket       = "aiquantmaker-tfstate"
  #   key          = "prod/terraform.tfstate"
  #   region       = "ap-northeast-2"
  #   use_lockfile = true
  # }
}

provider "aws" {
  region = var.aws_region

  default_tags {
    tags = {
      Project   = var.project_name
      ManagedBy = "terraform"
    }
  }
}

# ACM 인증서는 us-east-1이 아니어도 ALB용으로는 리전 무관하게 발급 가능하지만,
# Route53/ACM 리소스 자체는 var.aws_region에서 관리한다. (CloudFront를 쓰게 되면 그때
# us-east-1 provider alias가 추가로 필요하다 — 지금 구조는 ALB 기준이라 불필요하다.)
