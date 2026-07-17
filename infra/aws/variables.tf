variable "aws_region" { type = string, default = "us-east-1" }
variable "project" { type = string, default = "forgepilot" }
variable "vpc_id" { type = string }
variable "private_subnet_ids" { type = list(string) }
variable "security_group_ids" { type = list(string) }
variable "backend_image" { type = string }
variable "frontend_image" { type = string }
variable "database_url_secret_arn" { type = string }
variable "jwt_secret_arn" { type = string }
variable "redis_url" { type = string }
variable "public_api_url" { type = string }
variable "frontend_url" { type = string }
