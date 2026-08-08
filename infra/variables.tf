variable "project_name" {
  description = "리소스 이름/태그 접두어"
  type        = string
  default     = "aiquantmaker"
}

variable "aws_region" {
  description = "배포 리전"
  type        = string
  default     = "ap-northeast-2" # 서울 — 사용자(한국)와 FMP/Anthropic 호출 지연시간 기준으로는 큰 차이 없음, 관리 편의상 서울 기본값
}

variable "domain_name" {
  description = "루트 도메인 (예: aiquantmaker.com). 프론트는 이 도메인, API는 api.<domain_name> 서브도메인으로 뜬다."
  type        = string
  default     = "aiquantmaker.com"
}

variable "manage_domain_registration" {
  description = <<-EOT
    true면 Terraform이 Route53으로 도메인 자체를 등록(구매)한다 — registrant_contact 변수가 필수이며,
    apply 시 실제로 AWS 계정에 비용이 청구된다. false면 도메인은 이미 다른 곳(또는 Route53 콘솔)에서
    등록되어 있다고 가정하고, Terraform은 호스팅 영역(hosted zone)만 만든다 — 이 경우 등록 대행사에서
    네임서버를 이 호스팅 영역의 NS 레코드(outputs.name_servers)로 바꿔줘야 한다.
  EOT
  type        = bool
  default     = false
}

variable "registrant_contact" {
  description = "manage_domain_registration=true일 때만 필요. ICANN 등록에 실제 본인 정보가 들어간다."
  type = object({
    first_name     = string
    last_name      = string
    email          = string
    phone_number   = string # 형식: "+82.1012345678"
    address_line_1 = string
    city           = string
    state          = string
    country_code   = string # 예: "KR"
    zip_code       = string
  })
  default   = null
  sensitive = true
}

variable "fmp_api_key" {
  description = "Financial Modeling Prep API 키 — terraform.tfvars(gitignore 대상)로 주입"
  type        = string
  sensitive   = true
}

variable "fred_api_key" {
  description = "FRED API 키"
  type        = string
  sensitive   = true
}

variable "anthropic_api_key" {
  description = "Anthropic API 키"
  type        = string
  sensitive   = true
}

variable "openai_api_key" {
  description = "OpenAI API 키"
  type        = string
  sensitive   = true
  default     = ""
}

variable "gemini_api_key" {
  description = "Gemini API 키 (OpenAI 호환 엔드포인트로 호출, core/llm_client.py 참고)"
  type        = string
  sensitive   = true
  default     = ""
}

variable "llm_provider" {
  description = "가설/설명 생성에 쓸 LLM 공급자: openai 또는 gemini (core/llm_client.py의 LLM_PROVIDER)"
  type        = string
  default     = "openai"
}

variable "jwt_secret" {
  description = "로그인 JWT 서명 키. 반드시 무작위 긴 문자열로(예: `openssl rand -hex 32`) — 유출되면 누구나 토큰을 위조할 수 있다."
  type        = string
  sensitive   = true
}

variable "api_image_tag" {
  description = "ECR api 리포지토리에서 배포할 이미지 태그"
  type        = string
  default     = "latest"
}

variable "web_image_tag" {
  description = "ECR web 리포지토리에서 배포할 이미지 태그"
  type        = string
  default     = "latest"
}

variable "api_desired_count" {
  description = "API ECS 태스크 개수. live_tracking 기록이 아직 로컬 JSON+EFS라 2개 이상으로 늘리면 파일 잠금 없이 동시에 써서 데이터가 꼬일 수 있다 — 로그인/DB 마이그레이션 전에는 1 유지 권장."
  type        = number
  default     = 1
}

variable "web_desired_count" {
  description = "Web ECS 태스크 개수 (프론트는 상태가 없어 자유롭게 늘려도 된다)"
  type        = number
  default     = 1
}
