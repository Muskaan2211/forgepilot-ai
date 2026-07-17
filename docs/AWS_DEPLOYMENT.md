# AWS deployment blueprint

The included Terraform defines ECS Fargate task definitions and services, CloudWatch log groups, IAM execution roles, and Secrets Manager integration. A production deployment should connect the services to an Application Load Balancer and use:

- Amazon RDS for PostgreSQL with the pgvector extension
- Amazon ElastiCache for Redis
- Amazon ECR for frontend and backend images
- AWS Secrets Manager for database and JWT secrets
- AWS Distro for OpenTelemetry or an OTLP-compatible collector
- Route 53 and ACM for HTTPS

The GitHub Actions workflow uses OIDC rather than long-lived AWS access keys. Supply `AWS_DEPLOY_ROLE_ARN` and `PUBLIC_API_URL` as repository secrets.
