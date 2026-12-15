# modules/auto-reviewer

Automatic AI review (ADR 0035), deployed only when `enable_auto_reviewer = true` (default off).

- **`auto-reviewer` Lambda** (Node 22, arm64, 600 s timeout, reserved concurrency 20), **outside the VPC**: it reaches Bedrock, `raw.githubusercontent.com` (pinned excerpts) and the API's public origin directly. It has no GitHub credential and never writes anywhere but the API's HMAC `/internal/events` path. Env: `TASK_API_BASE`, `INTERNAL_HMAC_SECRET_ARN` (the `REQUIRED_ENV` of `infra/lambdas/auto-reviewer/main.ts`), `AUTO_REVIEW_MODELS`, `AUTO_REVIEW`. Async invokes are not retried by Lambda (`maximum_retry_attempts = 0`); Bedrock SDK calls retry transient 429/5xx up to 4 attempts.
- **Role**: `bedrock:InvokeModel` (which also authorises Converse) on the configured review panel (`global.amazon.ergo-1.0`, `global.xai.grok-4.7`, `global.moonshotai.kimi-k3.1` — cheapest-first cascade, Kimi K3.1 tie-breaker) and its foundation-model ARNs only; `secretsmanager:GetSecretValue` on the internal HMAC secret only; its own log group.
- **API host**: a separate role policy `auto-reviewer-invoke` on the API host role gives `lambda:InvokeFunction` on this function only. It is a new resource, so enabling the module changes nothing that exists. The host does not learn the name from user data (that would replace the instance): the operator adds `AUTO_REVIEW_FUNCTION_NAME=<prefix>-auto-reviewer` to `/etc/shrincs/api.env`.
- **Alerts**: metric filters on the API host log group and the function's log group for `ALERT auto-review-failed` and `ALERT auto-review-budget-exhausted` (namespace `Shrincs/AutoReview`), alarms to the observability SNS topic, plus a Lambda `Errors` alarm.
- **Budget**: enforced in code. The API reserves $2 per item against $2,000 a day and $30,000 a month (owner decision 2026-12-13; $500/$5,000 and $50/$1,000 before) before each dispatch; the function checks every call's worst case against the item's $2.

Implements: 03 §2.3 C (model calls, budget), §3.2. ADR 0035.

Operator check: the foundation-model ARN list is UNVERIFIED (as in modules/orchestrator); confirm it with `aws bedrock get-inference-profile`.
