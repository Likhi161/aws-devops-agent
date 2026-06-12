variable "aws_region" {
  description = "AWS region"
  type        = string
  default     = "ap-south-1"
}

variable "instance_type" {
  description = "EC2 instance type"
  type        = string
  default     = "t3.medium"
}

variable "project_name" {
  description = "Name of the project"
  type        = string
  default     = "aws-devops-copilot"
}

variable "dynamodb_table_name" {
  description = "Name of the DynamoDB table for chat history"
  type        = string
  default     = "ChatHistory"
}
