variable "aws_region" {
  type    = string
  default = "ap-northeast-2"
}

variable "project_name" {
  type    = string
  default = "aiquantmaker"
}

variable "instance_type" {
  description = "로컬에서 만든 이미지가 x86 이므로 x86 계열을 쓴다."
  type        = string
  default     = "t3.small"
}

variable "cpu_credits" {
  description = "standard: 크레딧이 떨어지면 느려지지만 추가 요금 없음. unlimited: 느려지지 않지만 추가 요금 가능."
  type        = string
  default     = "standard"
}

variable "desired_capacity" {
  description = "1 이면 켜짐, 0 이면 꺼짐. 쉬는 날은 0 으로 둔다."
  type        = number
  default     = 1
}

variable "site_address" {
  description = "도메인이 있으면 적는다. 비우면 HTTP(80) 만 연다."
  type        = string
  default     = ""
}

variable "backup_minutes" {
  description = "S3 백업 간격(분)"
  type        = number
  default     = 5
}

variable "compose_version" {
  type    = string
  default = "v2.39.2"
}
