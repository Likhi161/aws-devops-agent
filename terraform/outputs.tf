output "instance_public_ip" {
  description = "Public IP address of the EC2 instance"
  value       = aws_instance.app_server.public_ip
}

output "dynamodb_table_name" {
  description = "DynamoDB table name"
  value       = aws_dynamodb_table.chat_history.name
}

output "iam_role_name" {
  description = "IAM Role attached to the instance"
  value       = aws_iam_role.ec2_role.name
}
