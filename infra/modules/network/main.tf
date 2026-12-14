# network: main VPC (10.42.0.0/16) + separate runner VPC (10.43.0.0/16), no peering, no NAT.
# 03 §2.1 principles 3 and 5, §2.3 B (Network & DNS Firewall), §3.1. Threats T-16, A-04.
# Owner decision (session 2): the API host sits in a PRIVATE subnet. Private subnets reach S3 and DynamoDB
# through gateway endpoints and everything else only through the egress proxy. There is no NAT gateway.

terraform {
  required_providers {
    aws = { source = "hashicorp/aws" }
  }
}

data "aws_caller_identity" "current" {}

locals {
  account_id         = data.aws_caller_identity.current.account_id
  runner_bucket_arns = flatten([for b in var.runner_bucket_names : ["arn:aws:s3:::${b}", "arn:aws:s3:::${b}/*"]])
  main_bucket_arns   = flatten([for b in var.main_vpc_bucket_names : ["arn:aws:s3:::${b}", "arn:aws:s3:::${b}/*"]])
  # 03 §2.3 B: DNS Firewall allows only the exact bucket FQDNs.
  runner_allowed_fqdns = [for b in var.runner_bucket_names : "${b}.s3.${var.region}.amazonaws.com."]
  private_route_tables = { api = aws_route_table.api.id, orchestrator = aws_route_table.orchestrator.id, train = aws_route_table.train.id }
}

# ---------------------------------------------------------------- main VPC

resource "aws_vpc" "main" {
  cidr_block           = var.main_vpc_cidr
  enable_dns_support   = true
  enable_dns_hostnames = true
  tags                 = { Name = var.name_prefix, "shrincs:role" = "network" }
}

# Lock down the default SG so nothing lands in an open group by accident.
resource "aws_default_security_group" "main" {
  vpc_id = aws_vpc.main.id
  tags   = { Name = "${var.name_prefix}-default-unused", "shrincs:role" = "network" }
}

# The internet gateway serves the public subnets (egress proxy, bake VM). CloudFront VPC origins also
# require the VPC to have an internet gateway, even though the API host itself has no public address.
resource "aws_internet_gateway" "main" {
  vpc_id = aws_vpc.main.id
  tags   = { Name = "${var.name_prefix}-igw", "shrincs:role" = "network" }
}

resource "aws_subnet" "public" {
  count                   = length(var.public_subnet_cidrs)
  vpc_id                  = aws_vpc.main.id
  cidr_block              = var.public_subnet_cidrs[count.index]
  availability_zone       = var.azs[count.index]
  map_public_ip_on_launch = false # public addresses are requested per instance
  tags                    = { Name = "${var.name_prefix}-public-${count.index}", "shrincs:role" = "public" }
}

# API host: private, no public IP, reached only by CloudFront through a VPC origin.
resource "aws_subnet" "api" {
  vpc_id                  = aws_vpc.main.id
  cidr_block              = var.api_subnet_cidr
  availability_zone       = var.api_subnet_az
  map_public_ip_on_launch = false
  tags                    = { Name = "${var.name_prefix}-api", "shrincs:role" = "web" }
}

resource "aws_subnet" "orchestrator" {
  vpc_id                  = aws_vpc.main.id
  cidr_block              = var.orchestrator_subnet_cidr
  availability_zone       = var.azs[0]
  map_public_ip_on_launch = false
  tags                    = { Name = "${var.name_prefix}-orchestrator", "shrincs:role" = "orchestrator" }
}

# The merge-train host (modules/merge-train, ADR 5098): private, no public IP, egress only through the proxy.
resource "aws_subnet" "train" {
  vpc_id                  = aws_vpc.main.id
  cidr_block              = var.train_subnet_cidr
  availability_zone       = var.azs[0]
  map_public_ip_on_launch = false
  tags                    = { Name = "${var.name_prefix}-train", "shrincs:role" = "train" }
}

resource "aws_subnet" "bake" {
  vpc_id                  = aws_vpc.main.id
  cidr_block              = var.bake_subnet_cidr
  availability_zone       = var.azs[0]
  map_public_ip_on_launch = true # temporary bake VM needs egress (03 §2.3 B image supply chain)
  tags                    = { Name = "${var.name_prefix}-bake", "shrincs:role" = "bake" }
}

resource "aws_route_table" "public" {
  vpc_id = aws_vpc.main.id
  tags   = { Name = "${var.name_prefix}-public", "shrincs:role" = "public" }
}

resource "aws_route" "public_default" {
  route_table_id         = aws_route_table.public.id
  destination_cidr_block = "0.0.0.0/0"
  gateway_id             = aws_internet_gateway.main.id
}

resource "aws_route_table_association" "public" {
  count          = length(aws_subnet.public)
  subnet_id      = aws_subnet.public[count.index].id
  route_table_id = aws_route_table.public.id
}

resource "aws_route_table_association" "bake" {
  subnet_id      = aws_subnet.bake.id
  route_table_id = aws_route_table.public.id
}

# Private route tables: only `local` plus the gateway-endpoint routes. No 0.0.0.0/0 route exists.
resource "aws_route_table" "api" {
  vpc_id = aws_vpc.main.id
  tags   = { Name = "${var.name_prefix}-api", "shrincs:role" = "web" }
}

resource "aws_route_table_association" "api" {
  subnet_id      = aws_subnet.api.id
  route_table_id = aws_route_table.api.id
}

resource "aws_route_table" "orchestrator" {
  vpc_id = aws_vpc.main.id
  tags   = { Name = "${var.name_prefix}-orchestrator", "shrincs:role" = "orchestrator" }
}

resource "aws_route_table_association" "orchestrator" {
  subnet_id      = aws_subnet.orchestrator.id
  route_table_id = aws_route_table.orchestrator.id
}

resource "aws_route_table" "train" {
  vpc_id = aws_vpc.main.id
  tags   = { Name = "${var.name_prefix}-train", "shrincs:role" = "train" }
}

resource "aws_route_table_association" "train" {
  subnet_id      = aws_subnet.train.id
  route_table_id = aws_route_table.train.id
}

resource "aws_vpc_endpoint" "main_s3" {
  vpc_id            = aws_vpc.main.id
  service_name      = "com.amazonaws.${var.region}.s3"
  vpc_endpoint_type = "Gateway"
  route_table_ids   = values(local.private_route_tables)
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Sid       = "ProjectBucketsOnly"
      Effect    = "Allow"
      Principal = "*"
      Action    = ["s3:GetObject", "s3:PutObject", "s3:PutObjectRetention", "s3:DeleteObject", "s3:ListBucket", "s3:GetBucketLocation"]
      Resource  = local.main_bucket_arns
    }]
  })
  tags = { Name = "${var.name_prefix}-s3", "shrincs:role" = "network" }
}

resource "aws_vpc_endpoint" "main_dynamodb" {
  vpc_id            = aws_vpc.main.id
  service_name      = "com.amazonaws.${var.region}.dynamodb"
  vpc_endpoint_type = "Gateway"
  route_table_ids   = values(local.private_route_tables)
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Sid       = "ProjectTablesOnly"
      Effect    = "Allow"
      Principal = "*"
      Action    = "dynamodb:*"
      Resource  = ["arn:aws:dynamodb:${var.region}:${local.account_id}:table/${var.name_prefix}-*"]
    }]
  })
  tags = { Name = "${var.name_prefix}-dynamodb", "shrincs:role" = "network" }
}

# ---------------------------------------------------------------- runner VPC (no IGW, no NAT, no peering)

resource "aws_vpc" "runners" {
  cidr_block           = var.runner_vpc_cidr
  enable_dns_support   = true
  enable_dns_hostnames = false
  tags                 = { Name = "shrincs-runners", "shrincs:role" = "runner-network" }
}

resource "aws_default_security_group" "runners" {
  vpc_id = aws_vpc.runners.id
  tags   = { Name = "shrincs-runners-default-unused", "shrincs:role" = "runner-network" }
}

resource "aws_subnet" "runner" {
  count                   = length(var.runner_subnet_cidrs)
  vpc_id                  = aws_vpc.runners.id
  cidr_block              = var.runner_subnet_cidrs[count.index]
  availability_zone       = var.azs[count.index]
  map_public_ip_on_launch = false
  tags                    = { Name = "shrincs-runners-${count.index}", "shrincs:role" = "job" }
}

# Only the implicit `local` route plus the S3 gateway endpoint route. No 0.0.0.0/0 route exists.
resource "aws_route_table" "runners" {
  vpc_id = aws_vpc.runners.id
  tags   = { Name = "shrincs-runners", "shrincs:role" = "runner-network" }
}

resource "aws_route_table_association" "runner" {
  count          = length(aws_subnet.runner)
  subnet_id      = aws_subnet.runner[count.index].id
  route_table_id = aws_route_table.runners.id
}

resource "aws_vpc_endpoint" "runner_s3" {
  vpc_id            = aws_vpc.runners.id
  service_name      = "com.amazonaws.${var.region}.s3"
  vpc_endpoint_type = "Gateway"
  route_table_ids   = [aws_route_table.runners.id]
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Sid       = "ProjectRunnerBucketsOnly"
      Effect    = "Allow"
      Principal = "*"
      Action    = ["s3:GetObject", "s3:PutObject"]
      Resource  = local.runner_bucket_arns
    }]
  })
  tags = { Name = "shrincs-runners-s3", "shrincs:role" = "runner-network" }
}

# NACLs can't express "S3 only" by prefix list, so the controls are: no route, SG egress to the S3 prefix
# list only, and the DNS Firewall below.

# ---------------------------------------------------------------- Route 53 Resolver DNS Firewall (runner VPC)

resource "aws_route53_resolver_firewall_domain_list" "runner_allow" {
  name    = "${var.name_prefix}-runner-allow"
  domains = local.runner_allowed_fqdns
}

resource "aws_route53_resolver_firewall_domain_list" "runner_block_all" {
  name    = "${var.name_prefix}-runner-block-all"
  domains = ["*."]
}

resource "aws_route53_resolver_firewall_rule_group" "runner" {
  name = "${var.name_prefix}-runner"
}

resource "aws_route53_resolver_firewall_rule" "allow_buckets" {
  name                    = "allow-project-buckets"
  action                  = "ALLOW"
  firewall_domain_list_id = aws_route53_resolver_firewall_domain_list.runner_allow.id
  firewall_rule_group_id  = aws_route53_resolver_firewall_rule_group.runner.id
  priority                = 100
  # S3 regional names answer with a CNAME chain (<bucket>.s3.us-east-1.amazonaws.com -> s3-r-w.us-east-1.amazonaws.com).
  # With the default INSPECT_REDIRECTION_DOMAIN the chain target is evaluated again and hits block-all, so runners could
  # not resolve their own buckets. TRUST_REDIRECTION_DOMAIN trusts the answer's chain only after the *queried* name
  # matched this exact allow list; it is set on this ALLOW rule only. UNVERIFIED against AWS (no live resolver test yet).
  firewall_domain_redirection_action = "TRUST_REDIRECTION_DOMAIN"
}

resource "aws_route53_resolver_firewall_rule" "block_everything_else" {
  name                    = "block-all-other-names"
  action                  = "BLOCK"
  block_response          = "NXDOMAIN"
  firewall_domain_list_id = aws_route53_resolver_firewall_domain_list.runner_block_all.id
  firewall_rule_group_id  = aws_route53_resolver_firewall_rule_group.runner.id
  priority                = 200
}

resource "aws_route53_resolver_firewall_rule_group_association" "runner" {
  name                   = "${var.name_prefix}-runner"
  firewall_rule_group_id = aws_route53_resolver_firewall_rule_group.runner.id
  vpc_id                 = aws_vpc.runners.id
  priority               = 101
}

# Fail closed: if DNS Firewall is impaired, queries are blocked rather than allowed.
resource "aws_route53_resolver_firewall_config" "runner" {
  resource_id        = aws_vpc.runners.id
  firewall_fail_open = "DISABLED"
}
