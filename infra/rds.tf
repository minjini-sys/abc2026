# 로그인 사용자 + 사용자별 추적 목록(user_trackings)을 저장하는 Postgres.
# 로컬 개발은 SQLite를 쓰고(app/core/db.py 기본값), 배포에서만 DATABASE_URL로 여기를 가리킨다.
#
# 비용 참고: db.t4g.micro(버스터블) + 20GB gp3 기준 월 대략 $15~20 수준 (리전/가동시간에 따라 다름).
# 학생 프로젝트라 멀티 AZ는 껐다(가용성보다 비용 우선) — 필요해지면 multi_az = true로.

resource "random_password" "db" {
  length  = 32
  special = false # RDS 비밀번호에 특수문자가 섞이면 연결 문자열 이스케이프가 번거로워져서 뺐다
}

resource "aws_db_subnet_group" "main" {
  name       = "${var.project_name}-db"
  subnet_ids = aws_subnet.private[*].id
}

resource "aws_security_group" "rds" {
  name        = "${var.project_name}-rds"
  description = "RDS - allow 5432 from ECS tasks only"
  vpc_id      = aws_vpc.main.id

  ingress {
    from_port       = 5432
    to_port         = 5432
    protocol        = "tcp"
    security_groups = [aws_security_group.ecs.id]
  }
  ingress {
    from_port       = 5432
    to_port         = 5432
    protocol        = "tcp"
    security_groups = [aws_security_group.bastion.id]
  }
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = { Name = "${var.project_name}-rds-sg" }
}

resource "aws_db_instance" "main" {
  identifier     = "${var.project_name}-db"
  engine         = "postgres"
  engine_version = "16"
  instance_class = "db.t4g.micro"

  allocated_storage = 20
  storage_type      = "gp3"

  db_name  = "aiquantmaker"
  username = "aiquantmaker"
  password = random_password.db.result

  db_subnet_group_name   = aws_db_subnet_group.main.name
  vpc_security_group_ids = [aws_security_group.rds.id]
  publicly_accessible    = false
  multi_az               = false

  backup_retention_period = 1
  # 학생 프로젝트 기준 최종 스냅샷 없이 바로 destroy 가능하게 — 운영 서비스라면 false로 바꿀 것.
  skip_final_snapshot = true
}

locals {
  database_url = "postgresql://${aws_db_instance.main.username}:${random_password.db.result}@${aws_db_instance.main.endpoint}/${aws_db_instance.main.db_name}"
}
