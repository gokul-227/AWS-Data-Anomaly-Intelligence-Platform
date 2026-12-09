#!/bin/bash
set -e
echo "╔══════════════════════════════════════════════════════════════╗"
echo "║         SignalWatch AI — Deployment Script                   ║"
echo "╚══════════════════════════════════════════════════════════════╝"

PROJECT_ROOT="$(cd "$(dirname "$0")/.." && pwd)"; cd "$PROJECT_ROOT"

# Prerequisite Check
for cmd in docker aws terraform; do
  if ! command -v $cmd &>/dev/null; then echo "❌ $cmd is required."; exit 1; fi
done

if [ -z "$1" ]; then
    read -p "📧 Enter your email for notifications and login: " ALERT_EMAIL
else
    ALERT_EMAIL=$1
fi

if [[ ! $ALERT_EMAIL =~ ^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,4}$ ]]; then
    echo "❌ Invalid email format."
    exit 1
fi

echo "📦 [2/6] Building and pushing Lambda Docker image..."
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
REGION="${AWS_REGION:-us-east-1}"
ECR_REPO="signalwatch-api-repo"

aws ecr describe-repositories --repository-names ${ECR_REPO} >/dev/null 2>&1 || aws ecr create-repository --repository-name ${ECR_REPO} >/dev/null
aws ecr get-login-password --region ${REGION} | docker login --username AWS --password-stdin ${ACCOUNT_ID}.dkr.ecr.${REGION}.amazonaws.com

IMAGE_TAG=$(date +%s)
IMAGE_URI="${ACCOUNT_ID}.dkr.ecr.${REGION}.amazonaws.com/${ECR_REPO}:${IMAGE_TAG}"

docker build -t ${IMAGE_URI} -f backend/Dockerfile backend/
docker push ${IMAGE_URI}

echo "🏗️  [3/6] Provisioning infrastructure..."
cd infra
terraform init
terraform apply -auto-approve \
    -var="lambda_image_uri=${IMAGE_URI}" \
    -var="alert_email=${ALERT_EMAIL}"

USER_POOL_ID=$(terraform output -raw cognito_user_pool_id)
CLIENT_ID=$(terraform output -raw cognito_client_id)
API_URL=$(terraform output -raw api_gateway_url)
FRONTEND_URL=$(terraform output -raw cloudfront_url)
DATASETS_BUCKET=$(terraform output -raw s3_datasets_bucket)
FRONTEND_BUCKET_NAME=$(terraform output -raw s3_frontend_bucket)
DIST_ID=$(terraform output -raw cloudfront_distribution_id)

echo "👤 [4/6] Creating initial Cognito user..."
# Create user and send invitation email
aws cognito-idp admin-create-user \
    --user-pool-id "${USER_POOL_ID}" \
    --username "${ALERT_EMAIL}" \
    --user-attributes Name=email,Value="${ALERT_EMAIL}" Name=email_verified,Value=true \
    --desired-delivery-mediums EMAIL || echo "⚠️ User may already exist."

echo "🔨 [5/6] Building frontend..."
cd ../frontend
cat > .env << EOF
VITE_COGNITO_USER_POOL_ID=$USER_POOL_ID
VITE_COGNITO_CLIENT_ID=$CLIENT_ID
VITE_API_URL=$API_URL
EOF
npm install && npm run build

echo "🚀 [6/6] Deploying frontend to S3..."
cd dist
aws s3 sync . "s3://${FRONTEND_BUCKET_NAME}" --delete

echo "🧹 Invalidating CloudFront cache..."
if [ -n "$DIST_ID" ] && [ "$DIST_ID" != "None" ]; then
    aws cloudfront create-invalidation --distribution-id $DIST_ID --paths "/*" > /dev/null
    echo "✅ Invalidation triggered for $DIST_ID"
else
    echo "⚠️ Distribution ID not found. Invalidation skipped."
fi

echo "📊 [6/6] Syncing sample data..."
cd ../../data
aws s3 sync . "s3://${DATASETS_BUCKET}/sample-data/" --quiet

echo ""
echo "✨ Deployment Complete!"
echo "--------------------------------------------------"
echo "🌐 URL:      $FRONTEND_URL"
echo "📧 Login:    $ALERT_EMAIL"
echo "🔑 Check your email for a temporary password."
echo "--------------------------------------------------"
