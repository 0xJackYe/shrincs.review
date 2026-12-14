# merge-train: the record-PR merge train host (ADR 5098). One private m9g.large with no public IP, no ingress and
# no key pair. It keeps a bare mirror of the repository, builds a batch of record-only PRs as one --no-ff merge commit
# per PR, runs the checks a record-only merge group runs, and (live mode only) pushes main once per batch.
# Egress only through the proxy (allowlist-train.txt) plus the S3 and DynamoDB gateway endpoints. GitHub tokens come
# only from broker-train; no App key is on the host. 03 §2.1 principles 2 and 5, §2.3 C, §2.3 D, §3.3.

terraform {
  required_providers {
    aws = { source = "hashicorp/aws" }
  }
}

data "aws_caller_identity" "current" {}

locals {
  account_id     = data.aws_caller_identity.current.account_id
  release_prefix = "releases/merge-train/"
  broker_arn     = "arn:aws:lambda:${var.region}:${local.account_id}:function:${var.broker_function_name}"
  hygiene_arn    = "arn:aws:lambda:${var.region}:${local.account_id}:function:${var.hygiene_function_name}"
  table_name     = "${var.name_prefix}-merge-train"

  # IMDS, the S3 gateway endpoint names and DynamoDB never go through the proxy.
  no_proxy = join(",", ["169.254.169.254", "169.254.169.123", "localhost", "127.0.0.1", ".s3.${var.region}.amazonaws.com", "s3.${var.region}.amazonaws.com", "dynamodb.${var.region}.amazonaws.com"])

  # Non-secret configuration only (infra/train-host/README.md is the contract). Tokens are minted per use by
  # broker-train and held in the daemon's memory; nothing secret is written to disk.
  train_env = join("", [for k, v in {
    TRAIN_MODE            = var.mode
    CONTENT_REPO          = var.content_repo
    PLATFORM_REPO         = var.platform_repo
    TASK_API_BASE         = var.task_api_base
    AWS_REGION            = var.region
    HTTPS_PROXY           = var.proxy_url
    NO_PROXY              = local.no_proxy
    EVENTS_QUEUE_URL      = aws_sqs_queue.events.url
    STATE_TABLE           = aws_dynamodb_table.state.name
    STATUS_BUCKET         = var.site_bucket_name
    BROKER_FUNCTION_NAME  = var.broker_function_name
    HYGIENE_FUNCTION_NAME = var.hygiene_function_name
    LOG_GROUP             = aws_cloudwatch_log_group.train.name
    MIRROR_DIR            = "/var/lib/shrincs-train/mirror.git"
    WORK_DIR              = "/var/lib/shrincs-train/work"
  } : "${k}=${v}\n"])

  install_script = templatefile("${path.module}/install-release.sh.tftpl", {
    region         = var.region
    bucket         = var.artifacts_bucket_name
    release_prefix = local.release_prefix
  })

  # First-boot readiness (ADR 5070), as on the API host: every host the boot needs gives a real, allowed answer.
  egress_targets = [
    "proxy:http://ports.ubuntu.com/ubuntu-ports/dists/noble-updates/InRelease",
    "proxy:http://ports.ubuntu.com/ubuntu-ports/dists/noble-security/InRelease",
    "proxy:https://ssm.${var.region}.amazonaws.com/",
    "proxy:https://github.com/",
    "direct:https://${var.artifacts_bucket_name}.s3.${var.region}.amazonaws.com/",
  ]
  boot_conf = join("", concat(
    ["proxy=${var.proxy_url}\n"],
    [for t in local.egress_targets : "target=${t}\n"],
    [for name in sort(keys(var.apt_packages)) : "package=${name}=${var.apt_packages[name]}\n"],
  ))

  # The boot scripts are the API host's, unchanged (one implementation of ADR 5070 and 5071).
  user_data = templatefile("${path.module}/cloud-init.yaml.tftpl", {
    proxy_url              = var.proxy_url
    no_proxy               = local.no_proxy
    packages               = var.apt_packages
    train_env              = local.train_env
    install_script         = local.install_script
    release_version        = var.release_version
    release_sha256         = var.release_sha256
    egress_targets         = local.egress_targets
    boot_conf              = local.boot_conf
    wait_egress_script     = file("${path.module}/../web-host/boot/wait-egress.sh")
    ensure_packages_script = file("${path.module}/../web-host/boot/ensure-packages.sh")
    first_boot_script      = file("${path.module}/../web-host/boot/first-boot.sh")
    check_no_ssh_script    = file("${path.module}/../web-host/boot/check-no-ssh.sh")
  })
}

# ---------------------------------------------------------------- events queue (fed by webhook-ingest) and state

resource "aws_sqs_queue" "events_dlq" {
  name                      = "${var.name_prefix}-merge-train-events-dlq"
  message_retention_seconds = 1209600
  sqs_managed_sse_enabled   = true
  tags                      = { "shrincs:role" = "train" }
}

# Wake-ups only: the train re-reads GitHub before acting, and a 60-second scan covers anything lost here.
resource "aws_sqs_queue" "events" {
  name                       = "${var.name_prefix}-merge-train-events"
  message_retention_seconds  = 86400
  visibility_timeout_seconds = var.events_visibility_timeout_seconds
  receive_wait_time_seconds  = 20
  sqs_managed_sse_enabled    = true
  redrive_policy             = jsonencode({ deadLetterTargetArn = aws_sqs_queue.events_dlq.arn, maxReceiveCount = 5 })
  tags                       = { "shrincs:role" = "train" }
}

# Train state: the single-writer lock, the per-PR states and the batch history that the status API serves.
# pk/sk keys, expires_at TTL for history. Reached through the DynamoDB gateway endpoint (shrincs-review-* tables only).
resource "aws_dynamodb_table" "state" {
  name         = local.table_name
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "pk"
  range_key    = "sk"

  attribute {
    name = "pk"
    type = "S"
  }
  attribute {
    name = "sk"
    type = "S"
  }
  ttl {
    attribute_name = "expires_at"
    enabled        = true
  }
  point_in_time_recovery {
    enabled = false # rebuildable from GitHub; nothing here is the record of truth
  }
  tags = { "shrincs:role" = "train" }
}

# ---------------------------------------------------------------- network

data "aws_ec2_managed_prefix_list" "s3" {
  name = "com.amazonaws.${var.region}.s3"
}

data "aws_ec2_managed_prefix_list" "dynamodb" {
  name = "com.amazonaws.${var.region}.dynamodb"
}

resource "aws_security_group" "train" {
  name        = "${var.name_prefix}-merge-train"
  description = "Merge-train host: no ingress; egress to proxy, S3 and DynamoDB endpoints and resolver"
  vpc_id      = var.vpc_id
  tags        = { "shrincs:role" = "train" }
}

resource "aws_vpc_security_group_egress_rule" "train_to_proxy" {
  security_group_id = aws_security_group.train.id
  ip_protocol       = "tcp"
  from_port         = var.proxy_port
  to_port           = var.proxy_port
  cidr_ipv4         = var.proxy_cidr
  description       = "egress proxy (allowlist-train.txt only)"
}

resource "aws_vpc_security_group_egress_rule" "train_to_s3" {
  security_group_id = aws_security_group.train.id
  ip_protocol       = "tcp"
  from_port         = 443
  to_port           = 443
  prefix_list_id    = data.aws_ec2_managed_prefix_list.s3.id
  description       = "S3 gateway endpoint (release artifact)"
}

resource "aws_vpc_security_group_egress_rule" "train_to_dynamodb" {
  security_group_id = aws_security_group.train.id
  ip_protocol       = "tcp"
  from_port         = 443
  to_port           = 443
  prefix_list_id    = data.aws_ec2_managed_prefix_list.dynamodb.id
  description       = "DynamoDB gateway endpoint (train state)"
}

resource "aws_vpc_security_group_egress_rule" "train_dns" {
  for_each          = toset(["udp", "tcp"])
  security_group_id = aws_security_group.train.id
  ip_protocol       = each.value
  from_port         = 53
  to_port           = 53
  cidr_ipv4         = var.vpc_resolver_cidr
}

# ---------------------------------------------------------------- IAM

resource "aws_cloudwatch_log_group" "train" {
  name              = "/${var.name_prefix}/merge-train"
  retention_in_days = var.log_retention_days
  tags              = { "shrincs:role" = "train" }
}

data "aws_iam_policy_document" "ec2_assume" {
  statement {
    actions = ["sts:AssumeRole"]
    principals {
      type        = "Service"
      identifiers = ["ec2.amazonaws.com"]
    }
  }
}

resource "aws_iam_role" "train" {
  name               = "${var.name_prefix}-merge-train"
  assume_role_policy = data.aws_iam_policy_document.ec2_assume.json
  tags               = { "shrincs:role" = "train" }
}

# The API host's least-privilege SSM agent rights (no Parameter Store).
data "aws_iam_policy_document" "ssm_agent" {
  statement {
    sid = "SsmAgentCore"
    actions = [
      "ssm:UpdateInstanceInformation",
      "ssm:ListInstanceAssociations",
      "ssm:UpdateInstanceAssociationStatus",
      "ssm:DescribeInstanceProperties",
    ]
    resources = ["*"]
  }
  statement {
    sid = "SessionManagerChannels"
    actions = [
      "ssmmessages:CreateControlChannel",
      "ssmmessages:CreateDataChannel",
      "ssmmessages:OpenControlChannel",
      "ssmmessages:OpenDataChannel",
    ]
    resources = ["*"]
  }
  statement {
    sid = "RunCommandMessages"
    actions = [
      "ec2messages:AcknowledgeMessage",
      "ec2messages:DeleteMessage",
      "ec2messages:FailMessage",
      "ec2messages:GetEndpoint",
      "ec2messages:GetMessages",
      "ec2messages:SendReply",
    ]
    resources = ["*"]
  }
}

resource "aws_iam_role_policy" "train_ssm" {
  name   = "ssm-agent"
  role   = aws_iam_role.train.id
  policy = data.aws_iam_policy_document.ssm_agent.json
}

# No EC2, KMS or Secrets Manager rights: the host holds no key and reads no secret.
data "aws_iam_policy_document" "train" {
  statement {
    sid       = "Logs"
    actions   = ["logs:CreateLogStream", "logs:PutLogEvents", "logs:DescribeLogStreams"]
    resources = ["${aws_cloudwatch_log_group.train.arn}:*"]
  }
  statement {
    sid       = "ReadOwnRelease"
    actions   = ["s3:GetObject"]
    resources = ["arn:aws:s3:::${var.artifacts_bucket_name}/${local.release_prefix}*"]
  }
  statement {
    sid       = "Events"
    actions   = ["sqs:ReceiveMessage", "sqs:DeleteMessage", "sqs:ChangeMessageVisibility", "sqs:GetQueueAttributes"]
    resources = [aws_sqs_queue.events.arn]
  }
  # The status API: three JSON documents under data/api/merge-train/ of the site bucket, nothing else there.
  statement {
    sid       = "StatusDocuments"
    actions   = ["s3:PutObject"]
    resources = ["arn:aws:s3:::${var.site_bucket_name}/data/api/merge-train/*"]
  }
  statement {
    sid       = "State"
    actions   = ["dynamodb:GetItem", "dynamodb:PutItem", "dynamodb:UpdateItem", "dynamodb:DeleteItem", "dynamodb:Query", "dynamodb:BatchWriteItem"]
    resources = [aws_dynamodb_table.state.arn]
  }
  # Read-only tokens in dry-run, contents and pull_requests write when live: the scope is fixed in the broker.
  statement {
    sid       = "BrokerTrain"
    actions   = ["lambda:InvokeFunction"]
    resources = [local.broker_arn]
  }
  # The merge-group gate verdict for a batch's PRs (train.verdict): hygiene evaluates with its own secrets and writes nothing.
  statement {
    sid       = "HygieneVerdict"
    actions   = ["lambda:InvokeFunction"]
    resources = [local.hygiene_arn]
  }
}

resource "aws_iam_role_policy" "train" {
  name   = "merge-train"
  role   = aws_iam_role.train.id
  policy = data.aws_iam_policy_document.train.json
}

resource "aws_iam_instance_profile" "train" {
  name = "${var.name_prefix}-merge-train"
  role = aws_iam_role.train.name
}

# ---------------------------------------------------------------- the host

resource "aws_instance" "train" {
  ami                         = var.ami_id
  instance_type               = var.instance_type
  subnet_id                   = var.subnet_id
  associate_public_ip_address = false
  vpc_security_group_ids      = [aws_security_group.train.id]
  iam_instance_profile        = aws_iam_instance_profile.train.name
  # No key pair: admin access is SSM Session Manager only.

  dynamic "credit_specification" {
    for_each = startswith(var.instance_type, "t") ? [1] : []
    content {
      cpu_credits = "standard"
    }
  }

  metadata_options {
    http_endpoint               = "enabled"
    http_tokens                 = "required"
    http_put_response_hop_limit = 1
  }

  root_block_device {
    volume_type           = "gp3"
    volume_size           = var.root_volume_gib
    encrypted             = true
    delete_on_termination = true
  }

  user_data_base64 = base64gzip(local.user_data)

  depends_on = [
    terraform_data.boot_dependencies,
    aws_vpc_security_group_egress_rule.train_to_proxy,
    aws_vpc_security_group_egress_rule.train_to_s3,
    aws_vpc_security_group_egress_rule.train_to_dynamodb,
    aws_vpc_security_group_egress_rule.train_dns,
    aws_iam_role_policy.train,
    aws_iam_role_policy.train_ssm,
  ]

  # No backup tag: the mirror and the worktrees are rebuilt from GitHub, the state lives in DynamoDB.
  tags        = { Name = "${var.name_prefix}-merge-train", "shrincs:role" = "train" }
  volume_tags = { "shrincs:role" = "train" }

  # Boot configuration runs once. Upgrades use `shrincs-install-release` over SSM Run Command; a mode change
  # (dry-run to live) is applied in place over SSM by editing /etc/shrincs/train.env (infra/train-host/README.md).
  lifecycle {
    ignore_changes = [ami, user_data, user_data_base64]
    precondition {
      condition     = length(base64gzip(local.user_data)) * 3 / 4 <= 16384
      error_message = "Merge-train user data exceeds EC2's 16 KiB limit even gzip-compressed."
    }
    precondition {
      condition     = can(regex("^[0-9a-f]{64}$", var.release_sha256)) && can(regex("^[A-Za-z0-9._-]+$", var.release_version))
      error_message = "merge_train_release_version and merge_train_release_sha256 must be set (upload the release to releases/merge-train/ first)."
    }
  }
}

resource "terraform_data" "boot_dependencies" {
  input = var.boot_dependencies
}

# ---------------------------------------------------------------- alarms

# Auto-recover on system status-check failure; the root volume (and so the mirror) survives a recover.
resource "aws_cloudwatch_metric_alarm" "train_recover" {
  alarm_name          = "${var.name_prefix}-merge-train-auto-recover"
  namespace           = "AWS/EC2"
  metric_name         = "StatusCheckFailed_System"
  dimensions          = { InstanceId = aws_instance.train.id }
  statistic           = "Maximum"
  period              = 60
  evaluation_periods  = 2
  threshold           = 1
  comparison_operator = "GreaterThanOrEqualToThreshold"
  alarm_actions       = ["arn:aws:automate:${var.region}:ec2:recover"]
}

# Events the host failed five times: the 60-second scan still covers them, but the host is unhealthy.
resource "aws_cloudwatch_metric_alarm" "events_dlq" {
  alarm_name          = "${var.name_prefix}-merge-train-events-dlq"
  alarm_description   = "Merge-train events reached the dead-letter queue (ADR 5098). Check the host: journalctl -u shrincs-merge-train."
  namespace           = "AWS/SQS"
  metric_name         = "ApproximateNumberOfMessagesVisible"
  dimensions          = { QueueName = aws_sqs_queue.events_dlq.name }
  statistic           = "Maximum"
  period              = 300
  evaluation_periods  = 1
  threshold           = 1
  comparison_operator = "GreaterThanOrEqualToThreshold"
  treat_missing_data  = "notBreaching"
  alarm_actions       = [var.alerts_topic_arn]
}
