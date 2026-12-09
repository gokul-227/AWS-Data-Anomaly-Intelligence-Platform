resource "aws_iam_role" "lambda" {
  name = "${var.project_prefix}-lambda-role"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{ Action = "sts:AssumeRole", Effect = "Allow", Principal = { Service = "lambda.amazonaws.com" } }]
  })
  tags = local.tags
}

resource "aws_iam_role_policy" "lambda" {
  name = "${var.project_prefix}-lambda-policy"
  role = aws_iam_role.lambda.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      { Effect = "Allow", Action = ["s3:GetObject", "s3:PutObject", "s3:DeleteObject", "s3:ListBucket"], Resource = [aws_s3_bucket.datasets.arn, "${aws_s3_bucket.datasets.arn}/*"] },
      { Effect = "Allow", Action = ["logs:CreateLogGroup", "logs:CreateLogStream", "logs:PutLogEvents"], Resource = "arn:aws:logs:*:*:*" },
      { Effect = "Allow", Action = ["dynamodb:PutItem", "dynamodb:Query", "dynamodb:Scan"], Resource = [aws_dynamodb_table.logs.arn] },
      { Effect = "Allow", Action = ["sns:Publish"], Resource = [aws_sns_topic.notifications.arn] },
      { Effect = "Allow", Action = ["events:PutRule", "events:PutTargets", "events:DeleteRule", "events:RemoveTargets"], Resource = "*" },
    ]
  })
}
