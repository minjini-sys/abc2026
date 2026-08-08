# API 키는 이미지에 굽지 않고 Secrets Manager에 저장 → ECS 태스크 정의가 실행 시점에 주입한다.
# 값 자체는 terraform.tfvars(gitignore 대상)에서 온다 — 이 파일에는 값이 하드코딩되지 않는다.

resource "aws_secretsmanager_secret" "api_keys" {
  name        = "${var.project_name}/api-keys"
  description = "FMP/FRED/Anthropic/OpenAI/Gemini API 키 — api ECS 태스크가 실행 시점에 주입받는다"
}

resource "aws_secretsmanager_secret_version" "api_keys" {
  secret_id = aws_secretsmanager_secret.api_keys.id
  secret_string = jsonencode({
    FMP_API_KEY       = var.fmp_api_key
    FRED_API_KEY      = var.fred_api_key
    ANTHROPIC_API_KEY = var.anthropic_api_key
    OPENAI_API_KEY    = var.openai_api_key
    GEMINI_API_KEY    = var.gemini_api_key
    DATABASE_URL      = local.database_url
    JWT_SECRET        = var.jwt_secret
  })
}
