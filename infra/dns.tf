# Route53 Domains API는 us-east-1에서만 동작한다 (도메인 "등록"에만 해당, 호스팅 영역/레코드는
# 리전 무관). manage_domain_registration=false면 이 provider는 그냥 안 쓰인다.
provider "aws" {
  alias  = "us_east_1"
  region = "us-east-1"
  default_tags {
    tags = {
      Project   = var.project_name
      ManagedBy = "terraform"
    }
  }
}

resource "aws_route53_zone" "main" {
  name    = var.domain_name
  comment = "${var.project_name} — Terraform 관리"
}

# --- 도메인 등록 (선택) ------------------------------------------------------
# manage_domain_registration = true로 바꾸고 registrant_contact를 채운 뒤 apply하면
# 실제로 이 도메인을 구매한다 (AWS 계정에 즉시 청구됨). 이미 다른 등록기관(가비아, Namecheap 등)
# 에서 도메인을 갖고 있다면 false로 두고, 그 등록기관 콘솔에서 네임서버를 output.name_servers
# 값으로 바꿔주면 된다.
resource "aws_route53domains_registered_domain" "main" {
  count       = var.manage_domain_registration ? 1 : 0
  provider    = aws.us_east_1
  domain_name = var.domain_name

  admin_contact {
    contact_type   = "PERSON"
    first_name     = var.registrant_contact.first_name
    last_name      = var.registrant_contact.last_name
    email          = var.registrant_contact.email
    phone_number   = var.registrant_contact.phone_number
    address_line_1 = var.registrant_contact.address_line_1
    city           = var.registrant_contact.city
    state          = var.registrant_contact.state
    country_code   = var.registrant_contact.country_code
    zip_code       = var.registrant_contact.zip_code
  }
  registrant_contact {
    contact_type   = "PERSON"
    first_name     = var.registrant_contact.first_name
    last_name      = var.registrant_contact.last_name
    email          = var.registrant_contact.email
    phone_number   = var.registrant_contact.phone_number
    address_line_1 = var.registrant_contact.address_line_1
    city           = var.registrant_contact.city
    state          = var.registrant_contact.state
    country_code   = var.registrant_contact.country_code
    zip_code       = var.registrant_contact.zip_code
  }
  tech_contact {
    contact_type   = "PERSON"
    first_name     = var.registrant_contact.first_name
    last_name      = var.registrant_contact.last_name
    email          = var.registrant_contact.email
    phone_number   = var.registrant_contact.phone_number
    address_line_1 = var.registrant_contact.address_line_1
    city           = var.registrant_contact.city
    state          = var.registrant_contact.state
    country_code   = var.registrant_contact.country_code
    zip_code       = var.registrant_contact.zip_code
  }

  name_server {
    name = aws_route53_zone.main.name_servers[0]
  }
  name_server {
    name = aws_route53_zone.main.name_servers[1]
  }
  name_server {
    name = aws_route53_zone.main.name_servers[2]
  }
  name_server {
    name = aws_route53_zone.main.name_servers[3]
  }
}

# --- TLS 인증서 (ALB 443 리스너용) -------------------------------------------
resource "aws_acm_certificate" "main" {
  domain_name               = var.domain_name
  subject_alternative_names = ["api.${var.domain_name}", "www.${var.domain_name}"]
  validation_method         = "DNS"

  lifecycle {
    create_before_destroy = true
  }
}

resource "aws_route53_record" "cert_validation" {
  for_each = {
    for dvo in aws_acm_certificate.main.domain_validation_options : dvo.domain_name => {
      name   = dvo.resource_record_name
      record = dvo.resource_record_value
      type   = dvo.resource_record_type
    }
  }

  zone_id         = aws_route53_zone.main.zone_id
  name            = each.value.name
  type            = each.value.type
  records         = [each.value.record]
  ttl             = 60
  allow_overwrite = true
}

resource "aws_acm_certificate_validation" "main" {
  certificate_arn         = aws_acm_certificate.main.arn
  validation_record_fqdns = [for r in aws_route53_record.cert_validation : r.fqdn]
}

# --- ALB를 가리키는 레코드 (alb.tf에서 만든 ALB) -----------------------------
resource "aws_route53_record" "root" {
  zone_id = aws_route53_zone.main.zone_id
  name    = var.domain_name
  type    = "A"
  alias {
    name                   = aws_lb.main.dns_name
    zone_id                = aws_lb.main.zone_id
    evaluate_target_health = true
  }
}

resource "aws_route53_record" "www" {
  zone_id = aws_route53_zone.main.zone_id
  name    = "www.${var.domain_name}"
  type    = "A"
  alias {
    name                   = aws_lb.main.dns_name
    zone_id                = aws_lb.main.zone_id
    evaluate_target_health = true
  }
}

resource "aws_route53_record" "api" {
  zone_id = aws_route53_zone.main.zone_id
  name    = "api.${var.domain_name}"
  type    = "A"
  alias {
    name                   = aws_lb.main.dns_name
    zone_id                = aws_lb.main.zone_id
    evaluate_target_health = true
  }
}
