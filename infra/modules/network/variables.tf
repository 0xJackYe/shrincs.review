variable "name_prefix" {
  description = "Prefix for resource names."
  type        = string
}

variable "region" {
  description = "AWS region (03 §1: us-east-1)."
  type        = string
  default     = "us-east-1"
}

variable "azs" {
  description = "Two availability zones for the public and runner subnets (03 §3.1: two AZs). Index 0 hosts the API, orchestrator and bake subnets."
  type        = list(string)
  default     = ["us-east-1a", "us-east-1b"]
}

variable "main_vpc_cidr" {
  description = "Main VPC shrincs-review (03 §2.2, §3.1)."
  type        = string
  default     = "10.42.0.0/16"
}

variable "public_subnet_cidrs" {
  description = "Two /24 public subnets (03 §3.1). Index 0 hosts the egress proxy."
  type        = list(string)
  default     = ["10.42.0.0/24", "10.42.1.0/24"]
}

variable "api_subnet_cidr" {
  description = "Private /24 for the API host (owner decision: no public IP, CloudFront VPC origin only)."
  type        = string
  default     = "10.42.2.0/24"
}

variable "orchestrator_subnet_cidr" {
  description = "Private /24 orchestrator subnet, no internet route (03 §3.1)."
  type        = string
  default     = "10.42.10.0/24"
}

variable "train_subnet_cidr" {
  description = "Private /24 for the merge-train host (ADR 5098): no internet route, egress only through the proxy."
  type        = string
  default     = "10.42.11.0/24"
}

variable "bake_subnet_cidr" {
  description = "One /24 public subnet used only while an image bake runs (03 §3.1)."
  type        = string
  default     = "10.42.20.0/24"
}

variable "runner_vpc_cidr" {
  description = "Separate runner VPC shrincs-runners: no IGW, no NAT, no peering (03 §2.3 B, §3.1)."
  type        = string
  default     = "10.43.0.0/16"
}

variable "runner_subnet_cidrs" {
  description = "Two /20 private runner subnets (03 §3.1)."
  type        = list(string)
  default     = ["10.43.0.0/20", "10.43.16.0/20"]
}

variable "runner_bucket_names" {
  description = "Project buckets runners may reach (staging + results). Used by the runner S3 endpoint policy and the DNS Firewall allow-list (03 §2.3 B)."
  type        = list(string)
}

variable "main_vpc_bucket_names" {
  description = "Project buckets reachable through the main-VPC S3 gateway endpoint (API host and orchestrator subnets)."
  type        = list(string)
}

variable "api_subnet_az" {
  description = "AZ of the private API subnet. CloudFront VPC origins are not supported in every AZ ID: check the AZ ID (aws ec2 describe-availability-zones) against the VPC-origin documentation first."
  type        = string
  default     = "us-east-1a"
}
