variable "aws_region" {
  type    = string
  default = "us-east-1"
}

variable "project_prefix" {
  type    = string
  default = "signalwatch"
}

variable "environment" {
  type    = string
  default = "dev"
}

variable "lambda_image_uri" {
  type = string
}

variable "alert_email" {
  type = string
}
