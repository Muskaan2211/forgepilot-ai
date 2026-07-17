locals { name = var.project }

data "aws_iam_policy_document" "task_assume" {
  statement {
    actions = ["sts:AssumeRole"]
    principals { type = "Service", identifiers = ["ecs-tasks.amazonaws.com"] }
  }
}

resource "aws_ecs_cluster" "this" { name = local.name }
resource "aws_cloudwatch_log_group" "backend" { name = "/ecs/${local.name}/backend", retention_in_days = 30 }
resource "aws_cloudwatch_log_group" "frontend" { name = "/ecs/${local.name}/frontend", retention_in_days = 30 }

resource "aws_iam_role" "execution" {
  name = "${local.name}-ecs-execution"
  assume_role_policy = data.aws_iam_policy_document.task_assume.json
}

resource "aws_iam_role_policy_attachment" "execution" {
  role = aws_iam_role.execution.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AmazonECSTaskExecutionRolePolicy"
}

resource "aws_iam_role_policy" "secrets" {
  role = aws_iam_role.execution.id
  policy = jsonencode({ Version = "2012-10-17", Statement = [{ Effect = "Allow", Action = ["secretsmanager:GetSecretValue"], Resource = [var.database_url_secret_arn, var.jwt_secret_arn] }] })
}

resource "aws_iam_role" "task" {
  name = "${local.name}-ecs-task"
  assume_role_policy = data.aws_iam_policy_document.task_assume.json
}

resource "aws_ecs_task_definition" "backend" {
  family = "${local.name}-backend"
  network_mode = "awsvpc"
  requires_compatibilities = ["FARGATE"]
  cpu = 512
  memory = 1024
  execution_role_arn = aws_iam_role.execution.arn
  task_role_arn = aws_iam_role.task.arn
  container_definitions = jsonencode([{
    name = "backend", image = var.backend_image, essential = true,
    portMappings = [{ containerPort = 8000, protocol = "tcp" }],
    environment = [
      { name = "ENVIRONMENT", value = "production" },
      { name = "DEMO_MODE", value = "false" },
      { name = "REDIS_URL", value = var.redis_url },
      { name = "FRONTEND_URL", value = var.frontend_url },
      { name = "BACKEND_URL", value = var.public_api_url },
      { name = "CORS_ORIGINS", value = var.frontend_url }
    ],
    secrets = [
      { name = "DATABASE_URL", valueFrom = var.database_url_secret_arn },
      { name = "JWT_SECRET", valueFrom = var.jwt_secret_arn }
    ],
    logConfiguration = { logDriver = "awslogs", options = { awslogs-group = aws_cloudwatch_log_group.backend.name, awslogs-region = var.aws_region, awslogs-stream-prefix = "api" } }
  }])
}

resource "aws_ecs_task_definition" "frontend" {
  family = "${local.name}-frontend"
  network_mode = "awsvpc"
  requires_compatibilities = ["FARGATE"]
  cpu = 256
  memory = 512
  execution_role_arn = aws_iam_role.execution.arn
  task_role_arn = aws_iam_role.task.arn
  container_definitions = jsonencode([{
    name = "frontend", image = var.frontend_image, essential = true,
    portMappings = [{ containerPort = 3000, protocol = "tcp" }],
    environment = [{ name = "NEXT_PUBLIC_API_URL", value = "${var.public_api_url}/api/v1" }],
    logConfiguration = { logDriver = "awslogs", options = { awslogs-group = aws_cloudwatch_log_group.frontend.name, awslogs-region = var.aws_region, awslogs-stream-prefix = "web" } }
  }])
}

resource "aws_ecs_service" "backend" {
  name = "${local.name}-backend"
  cluster = aws_ecs_cluster.this.id
  task_definition = aws_ecs_task_definition.backend.arn
  desired_count = 2
  launch_type = "FARGATE"
  network_configuration { subnets = var.private_subnet_ids, security_groups = var.security_group_ids, assign_public_ip = false }
  deployment_circuit_breaker { enable = true, rollback = true }
}

resource "aws_ecs_service" "frontend" {
  name = "${local.name}-frontend"
  cluster = aws_ecs_cluster.this.id
  task_definition = aws_ecs_task_definition.frontend.arn
  desired_count = 2
  launch_type = "FARGATE"
  network_configuration { subnets = var.private_subnet_ids, security_groups = var.security_group_ids, assign_public_ip = false }
  deployment_circuit_breaker { enable = true, rollback = true }
}
