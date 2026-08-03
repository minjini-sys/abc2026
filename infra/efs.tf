# live_tracking/*.json은 런타임에 계속 쓰는 데이터인데 Fargate 컨테이너 로컬 디스크는
# 태스크가 재시작/재배포될 때마다 사라진다. EFS를 마운트해 그 디렉터리만 영속시킨다.
# (로그인/유저 DB를 붙이는 다음 단계에서는 이 데이터도 결국 RDS나 DynamoDB로 옮기는 게 맞다 —
# 지금은 기존 파일 기반 구조를 그대로 살리면서 배포만 되게 하는 최소 조치다.)

resource "aws_efs_file_system" "tracking_data" {
  creation_token = "${var.project_name}-tracking-data"
  encrypted      = true
  tags           = { Name = "${var.project_name}-tracking-data" }
}

resource "aws_efs_mount_target" "tracking_data" {
  count           = 2
  file_system_id  = aws_efs_file_system.tracking_data.id
  subnet_id       = aws_subnet.private[count.index].id
  security_groups = [aws_security_group.efs.id]
}

resource "aws_efs_access_point" "tracking_data" {
  file_system_id = aws_efs_file_system.tracking_data.id

  posix_user {
    uid = 1000
    gid = 1000
  }
  root_directory {
    path = "/live_tracking"
    creation_info {
      owner_uid   = 1000
      owner_gid   = 1000
      permissions = "755"
    }
  }
}
