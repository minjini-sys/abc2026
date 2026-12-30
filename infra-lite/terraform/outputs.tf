output "public_ip" {
  description = "서비스 주소 (고정 IP)"
  value       = aws_eip.server.public_ip
}

output "bucket" {
  description = "배포 묶음과 백업이 들어가는 버킷"
  value       = aws_s3_bucket.data.bucket
}

output "asg_name" {
  value = aws_autoscaling_group.server.name
}

output "turn_off" {
  description = "끄는 명령"
  value       = "aws autoscaling set-desired-capacity --region ${var.aws_region} --auto-scaling-group-name ${aws_autoscaling_group.server.name} --desired-capacity 0"
}

output "turn_on" {
  description = "켜는 명령"
  value       = "aws autoscaling set-desired-capacity --region ${var.aws_region} --auto-scaling-group-name ${aws_autoscaling_group.server.name} --desired-capacity 1"
}
