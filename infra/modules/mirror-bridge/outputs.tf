output "kms_key_id" {
  value = aws_kms_external_key.mirror_app.id
}

output "kms_key_arn" {
  value = aws_kms_external_key.mirror_app.arn
}

output "webhook_secret_arn" {
  value = aws_secretsmanager_secret.mirror_webhook.arn
}

output "broker_function_name" {
  value = aws_lambda_function.broker_mirror.function_name
}

output "webhook_function_name" {
  value = aws_lambda_function.mirror_webhook.function_name
}

output "translator_function_name" {
  value = aws_lambda_function.mirror_translator.function_name
}

output "sync_function_name" {
  value = aws_lambda_function.mirror_sync.function_name
}

output "state_table_name" {
  value = aws_dynamodb_table.mirror_state.name
}

output "feedback_queue_url" {
  value = aws_sqs_queue.feedback.url
}

output "sync_queue_url" {
  value = aws_sqs_queue.sync.url
}
