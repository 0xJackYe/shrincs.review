output "main_vpc_id" {
  value = aws_vpc.main.id
}

output "main_vpc_cidr" {
  value = aws_vpc.main.cidr_block
}

output "public_subnet_ids" {
  value = aws_subnet.public[*].id
}

output "api_subnet_id" {
  value = aws_subnet.api.id
}

output "api_subnet_cidr" {
  value = aws_subnet.api.cidr_block
}

output "orchestrator_subnet_id" {
  value = aws_subnet.orchestrator.id
}

output "orchestrator_subnet_cidr" {
  value = aws_subnet.orchestrator.cidr_block
}

output "train_subnet_id" {
  value = aws_subnet.train.id
}

output "train_subnet_cidr" {
  value = aws_subnet.train.cidr_block
}

output "train_route_table_association_id" {
  description = "The train subnet's route-table association (the train host boots only after it exists)."
  value       = aws_route_table_association.train.id
}

output "bake_subnet_id" {
  value = aws_subnet.bake.id
}

output "runner_vpc_id" {
  value = aws_vpc.runners.id
}

output "runner_vpc_cidr" {
  value = aws_vpc.runners.cidr_block
}

output "runner_subnet_ids" {
  value = aws_subnet.runner[*].id
}

output "runner_s3_endpoint_id" {
  description = "Used for the aws:SourceVpce lock on runner uploads (03 §2.3 B)."
  value       = aws_vpc_endpoint.runner_s3.id
}

output "main_s3_endpoint_id" {
  value = aws_vpc_endpoint.main_s3.id
}

output "main_dynamodb_endpoint_id" {
  value = aws_vpc_endpoint.main_dynamodb.id
}

# The Amazon-provided resolver is at the VPC base + 2.
output "main_vpc_resolver_cidr" {
  value = "${cidrhost(aws_vpc.main.cidr_block, 2)}/32"
}

output "runner_vpc_resolver_cidr" {
  value = "${cidrhost(aws_vpc.runners.cidr_block, 2)}/32"
}

output "api_route_table_association_id" {
  description = "The API subnet's route-table association (the API host boots only after it exists)."
  value       = aws_route_table_association.api.id
}

output "public_default_route_id" {
  description = "The public subnets' default route to the IGW (the egress proxy boots only after it exists)."
  value       = aws_route.public_default.id
}
