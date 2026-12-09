resource "aws_lambda_function" "api" {
  function_name    = "${var.project_prefix}-api"
  role             = aws_iam_role.lambda.arn
  package_type     = "Image"
  image_uri        = var.lambda_image_uri
  architectures    = ["arm64"]
  timeout          = 120
  memory_size      = 512

  environment {
    variables = {
      ENVIRONMENT         = var.environment
      S3_BUCKET_NAME      = aws_s3_bucket.datasets.id
      COGNITO_USER_POOL_ID = aws_cognito_user_pool.pool.id
      COGNITO_CLIENT_ID    = aws_cognito_user_pool_client.client.id
      SNS_TOPIC_ARN       = aws_sns_topic.notifications.arn
      DYNAMODB_LOG_TABLE  = aws_dynamodb_table.logs.name
    }
  }
  tags = local.tags
}
