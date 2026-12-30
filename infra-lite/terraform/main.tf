# 서버 한 대 구성. 기존 infra/ 의 NAT Gateway, ALB, RDS, bastion, EFS 를 쓰지 않는다.
#   - EC2 1대 (Auto Scaling 그룹, 0~1대) + Elastic IP, 퍼블릭 서브넷
#   - 들어오는 포트는 80, 443 뿐. 관리 접속은 SSM Session Manager (22번 포트를 열지 않는다)
#   - 계정 DB(SQLite)와 추적 기록은 서버 디스크에 두고 S3 로 주기적으로 백업한다

terraform {
  required_version = ">= 1.6"
  required_providers {
    aws    = { source = "hashicorp/aws", version = "~> 5.0" }
    random = { source = "hashicorp/random", version = "~> 3.0" }
  }
}

provider "aws" {
  region = var.aws_region
  default_tags {
    tags = { Project = var.project_name, Stack = "lite" }
  }
}

data "aws_availability_zones" "available" {
  state = "available"
}

data "aws_ssm_parameter" "al2023" {
  name = "/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64"
}

# ── 네트워크: 퍼블릭 서브넷만 ──────────────────────────────────────

resource "aws_vpc" "main" {
  cidr_block           = "10.20.0.0/16"
  enable_dns_support   = true
  enable_dns_hostnames = true
  tags                 = { Name = "${var.project_name}-lite" }
}

resource "aws_internet_gateway" "main" {
  vpc_id = aws_vpc.main.id
}

resource "aws_subnet" "public" {
  count                   = 2
  vpc_id                  = aws_vpc.main.id
  cidr_block              = cidrsubnet(aws_vpc.main.cidr_block, 8, count.index)
  availability_zone       = data.aws_availability_zones.available.names[count.index]
  map_public_ip_on_launch = true
  tags                    = { Name = "${var.project_name}-lite-public-${count.index}" }
}

resource "aws_route_table" "public" {
  vpc_id = aws_vpc.main.id
  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.main.id
  }
}

resource "aws_route_table_association" "public" {
  count          = 2
  subnet_id      = aws_subnet.public[count.index].id
  route_table_id = aws_route_table.public.id
}

resource "aws_security_group" "server" {
  name        = "${var.project_name}-lite-server"
  description = "HTTP and HTTPS in, everything out. No SSH: use SSM Session Manager."
  vpc_id      = aws_vpc.main.id

  ingress {
    description = "HTTP"
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
  ingress {
    description = "HTTPS"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

# 서버가 바뀌어도 주소는 그대로 두기 위한 고정 IP. 서버가 켜질 때 스스로 붙인다.
resource "aws_eip" "server" {
  domain = "vpc"
  tags   = { Name = "${var.project_name}-lite" }
}

# ── 저장소: 배포 묶음과 백업 ──────────────────────────────────────

resource "random_id" "bucket" {
  byte_length = 4
}

resource "aws_s3_bucket" "data" {
  bucket        = "${var.project_name}-lite-${random_id.bucket.hex}"
  force_destroy = true
}

resource "aws_s3_bucket_public_access_block" "data" {
  bucket                  = aws_s3_bucket.data.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

# ── 권한: SSM 접속, 자기 버킷, 자기 고정 IP 연결 ─────────────────────

data "aws_iam_policy_document" "assume_ec2" {
  statement {
    actions = ["sts:AssumeRole"]
    principals {
      type        = "Service"
      identifiers = ["ec2.amazonaws.com"]
    }
  }
}

resource "aws_iam_role" "server" {
  name               = "${var.project_name}-lite-server"
  assume_role_policy = data.aws_iam_policy_document.assume_ec2.json
}

resource "aws_iam_role_policy_attachment" "ssm" {
  role       = aws_iam_role.server.name
  policy_arn = "arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore"
}

data "aws_iam_policy_document" "server" {
  statement {
    actions   = ["s3:ListBucket"]
    resources = [aws_s3_bucket.data.arn]
  }
  statement {
    actions   = ["s3:GetObject", "s3:PutObject", "s3:DeleteObject"]
    resources = ["${aws_s3_bucket.data.arn}/*"]
  }
  statement {
    # AssociateAddress 는 고정 IP 와 인스턴스 양쪽에 권한이 필요하다. 이 프로젝트 태그가 붙은 것으로 한정한다.
    actions   = ["ec2:AssociateAddress"]
    resources = ["*"]
    condition {
      test     = "StringEquals"
      variable = "aws:ResourceTag/Project"
      values   = [var.project_name]
    }
  }
  statement {
    actions   = ["ssm:GetParameter"]
    resources = ["arn:aws:ssm:${var.aws_region}:*:parameter/${var.project_name}-lite/*"]
  }
}

resource "aws_iam_role_policy" "server" {
  name   = "server"
  role   = aws_iam_role.server.id
  policy = data.aws_iam_policy_document.server.json
}

resource "aws_iam_instance_profile" "server" {
  name = "${var.project_name}-lite-server"
  role = aws_iam_role.server.name
}

# ── 서버: 0~1대를 유지하는 Auto Scaling 그룹 ────────────────────────

resource "aws_launch_template" "server" {
  name_prefix   = "${var.project_name}-lite-"
  image_id      = data.aws_ssm_parameter.al2023.value
  instance_type = var.instance_type

  iam_instance_profile {
    arn = aws_iam_instance_profile.server.arn
  }

  vpc_security_group_ids = [aws_security_group.server.id]

  # 무제한(unlimited)으로 두면 CPU 를 오래 쓸 때 추가 요금이 붙는다. 기본은 standard.
  credit_specification {
    cpu_credits = var.cpu_credits
  }

  block_device_mappings {
    device_name = "/dev/xvda"
    ebs {
      volume_size           = 16
      volume_type           = "gp3"
      delete_on_termination = true
      encrypted             = true
    }
  }

  metadata_options {
    http_tokens                 = "required"
    http_put_response_hop_limit = 1
  }

  user_data = base64encode(templatefile("${path.module}/user_data.sh.tftpl", {
    region            = var.aws_region
    bucket            = aws_s3_bucket.data.bucket
    eip_allocation_id = aws_eip.server.allocation_id
    project           = "${var.project_name}-lite"
    site_address      = var.site_address
    compose_version   = var.compose_version
    backup_minutes    = var.backup_minutes
  }))

  tag_specifications {
    resource_type = "instance"
    tags          = { Name = "${var.project_name}-lite", Project = var.project_name, Stack = "lite" }
  }
  tag_specifications {
    resource_type = "volume"
    tags          = { Name = "${var.project_name}-lite", Project = var.project_name, Stack = "lite" }
  }
}

resource "aws_autoscaling_group" "server" {
  name                      = "${var.project_name}-lite"
  min_size                  = 0
  max_size                  = 1
  desired_capacity          = var.desired_capacity
  vpc_zone_identifier       = aws_subnet.public[*].id
  health_check_type         = "EC2"
  health_check_grace_period = 300

  launch_template {
    id      = aws_launch_template.server.id
    version = "$Latest"
  }
}
