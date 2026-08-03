output "alb_dns_name" {
  description = "ALB DNS 이름 (Route53 alias가 여기로 연결됨)"
  value       = aws_lb.main.dns_name
}

output "name_servers" {
  description = "manage_domain_registration=false일 때, 다른 등록기관 콘솔에 이 네임서버 4개를 설정해야 도메인이 이 인프라를 가리킨다"
  value       = aws_route53_zone.main.name_servers
}

output "ecr_web_repository_url" {
  value = aws_ecr_repository.web.repository_url
}

output "ecr_api_repository_url" {
  value = aws_ecr_repository.api.repository_url
}

output "ecs_cluster_name" {
  value = aws_ecs_cluster.main.name
}

output "web_url" {
  value = "https://${var.domain_name}"
}

output "api_url" {
  value = "https://api.${var.domain_name}"
}
