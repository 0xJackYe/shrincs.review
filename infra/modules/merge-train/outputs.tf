output "instance_id" {
  value = aws_instance.train.id
}

output "role_arn" {
  description = "The host's instance role: the only caller broker-train accepts."
  value       = aws_iam_role.train.arn
}

output "events_queue_arn" {
  value = aws_sqs_queue.events.arn
}

output "events_queue_url" {
  description = "webhook-ingest's TRAIN_QUEUE_URL."
  value       = aws_sqs_queue.events.url
}

output "queue_names" {
  value = [aws_sqs_queue.events.name, aws_sqs_queue.events_dlq.name]
}

output "state_table_name" {
  value = aws_dynamodb_table.state.name
}

output "state_table_arn" {
  description = "Train state. The status API (/api/v1/merge-train/*) gets read access to it in its own change."
  value       = aws_dynamodb_table.state.arn
}

output "log_group_name" {
  value = aws_cloudwatch_log_group.train.name
}
