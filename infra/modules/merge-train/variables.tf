variable "name_prefix" {
  type = string
}

variable "region" {
  type = string
}

variable "mode" {
  description = "dry-run: the host builds and validates batches and records what it would push; broker-train is read-only. live: it pushes to main (ADR 5098)."
  type        = string
  validation {
    condition     = contains(["dry-run", "live"], var.mode)
    error_message = "mode is dry-run or live."
  }
}

variable "vpc_id" {
  type = string
}

variable "subnet_id" {
  description = "The private train subnet (modules/network): no public IP, no internet route."
  type        = string
}

variable "vpc_resolver_cidr" {
  type = string
}

variable "proxy_url" {
  type = string
}

variable "proxy_cidr" {
  type = string
}

variable "proxy_port" {
  type    = number
  default = 3128
}

variable "ami_id" {
  description = "Stock Canonical Ubuntu 24.04 arm64 (the same image as the API host)."
  type        = string
}

variable "instance_type" {
  description = "Owner decision 2026-12-14: m9g.large (Graviton, 2 vCPU, 8 GiB, arm64), offered in all four us-east-1 AZs."
  type        = string
  default     = "m9g.large"
}

variable "root_volume_gib" {
  description = "Encrypted gp3 root: OS, the bare mirror of the repository, batch worktrees and node_modules."
  type        = number
  default     = 64
}

variable "artifacts_bucket_name" {
  description = "Holds the train release under releases/merge-train/ (private prefix, not served by CloudFront)."
  type        = string
}

variable "site_bucket_name" {
  description = "The site bucket: the host writes the public status documents to data/api/merge-train/ (served at /data/api/merge-train/)."
  type        = string
}

variable "release_version" {
  description = "Merge-train release to install at first boot (releases/merge-train/<version>.tar.gz)."
  type        = string
}

variable "release_sha256" {
  description = "sha256 of that tarball."
  type        = string
}

variable "apt_packages" {
  description = "Pinned apt packages (name => exact version) installed by cloud-init through the proxy."
  type        = map(string)
  default = {
    git      = "1:2.43.0-1ubuntu7.5" # verified 2026-12-14: ports.ubuntu.com noble-updates and noble-security main arm64 Packages indexes; merge-tree --write-tree needs git >= 2.38
    nftables = "1.0.9-1ubuntu0.2"    # verified 2026-12-14: ports.ubuntu.com noble-updates main arm64 Packages index
  }
}

variable "boot_dependencies" {
  description = "IDs the host must wait for before it boots (egress proxy, S3 gateway endpoint, train route-table association)."
  type        = list(string)
  default     = []
}

variable "broker_function_name" {
  description = "broker-train (modules/github-app-broker). The only way the host gets a GitHub token."
  type        = string
}

variable "hygiene_function_name" {
  description = "hygiene: the train asks it for the merge-group gate verdict of a batch's PRs (train.verdict, ADR 5098)."
  type        = string
}

variable "content_repo" {
  type = string
}

variable "platform_repo" {
  type = string
}

variable "task_api_base" {
  description = "https://<canonical hostname>: the implementer context index and the Task API."
  type        = string
}

variable "alerts_topic_arn" {
  description = "SNS topic for the dead-letter alarm (modules/observability)."
  type        = string
}

variable "log_retention_days" {
  type    = number
  default = 30
}

variable "events_visibility_timeout_seconds" {
  description = "How long a received train event stays invisible before it is delivered again."
  type        = number
  default     = 60
}
