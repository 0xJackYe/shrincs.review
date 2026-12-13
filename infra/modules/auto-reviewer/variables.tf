variable "name_prefix" {
  type = string
}

variable "region" {
  type    = string
  default = "us-east-1"
}

variable "task_api_base" {
  description = "https://<canonical hostname>; results go to <base>/internal/events (HMAC)."
  type        = string
}

variable "internal_hmac_secret_arn" {
  description = "The shared internal HMAC secret (modules/github-app-broker); the only secret this role can read."
  type        = string
}

variable "lambda_dist_dir" {
  type = string
}

variable "api_host_role_name" {
  description = "API host instance role (modules/web-host); gets lambda:InvokeFunction on this function only."
  type        = string
}

variable "api_log_group_name" {
  description = "API host log group (modules/web-host log_group_name); the ALERT metric filters read it."
  type        = string
}

variable "alerts_topic_arn" {
  description = "SNS alerts topic (modules/observability)."
  type        = string
}

variable "enabled" {
  description = "Sets AUTO_REVIEW in the function (false = the function skips every job). The API has its own AUTO_REVIEW switch."
  type        = bool
  default     = true
}

variable "bedrock_inference_profile_id" {
  description = "Cross-region inference profile (owner decision: Claude Opus 5.5)."
  type        = string
  default     = "us.anthropic.claude-opus-5-5"
}

variable "bedrock_foundation_model_arns" {
  description = "Foundation-model ARNs the inference profile routes to (IAM needs both the profile and these)."
  type        = list(string)
  # UNVERIFIED: confirm with `aws bedrock get-inference-profile --inference-profile-identifier us.anthropic.claude-opus-5-5`.
  default = [
    "arn:aws:bedrock:us-east-1::foundation-model/anthropic.claude-opus-5-5*",
    "arn:aws:bedrock:us-east-2::foundation-model/anthropic.claude-opus-5-5*",
    "arn:aws:bedrock:us-west-2::foundation-model/anthropic.claude-opus-5-5*",
  ]
}

variable "reserved_concurrency" {
  description = "Upper bound on parallel reviews (the API's budget reservation and AUTO_REVIEW_MAX_IN_FLIGHT guard spend and backpressure)."
  type        = number
  default     = 20
}

variable "lambda_log_retention_days" {
  type    = number
  default = 30
}
