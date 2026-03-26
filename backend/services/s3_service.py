"""S3 service — file storage and metadata persistence for SignalWatch AI."""

import os
import json
import boto3
from botocore.exceptions import ClientError

ENVIRONMENT = os.getenv("ENVIRONMENT", "development")


class S3Service:
    def __init__(self):
        self.bucket = os.getenv("S3_BUCKET_NAME", "signalwatch-datasets")
        self.region = os.getenv("AWS_REGION", "us-east-1")
        self.client = boto3.client("s3", region_name=self.region)

    def upload_file(self, content: bytes, key: str, file_type: str):
        content_types = {"csv": "text/csv", "json": "application/json"}
        self.client.put_object(
            Bucket=self.bucket, Key=key, Body=content,
            ContentType=content_types.get(file_type, "application/octet-stream"),
        )

    def download_file(self, key: str) -> bytes:
        response = self.client.get_object(Bucket=self.bucket, Key=key)
        return response["Body"].read()

    def delete_file(self, key: str):
        try:
            self.client.delete_object(Bucket=self.bucket, Key=key)
        except ClientError:
            pass

    def save_metadata(self, category: str, item_id: str, data: dict):
        key = f"metadata/{category}/{item_id}.json"
        self.client.put_object(
            Bucket=self.bucket, Key=key,
            Body=json.dumps(data, default=str), ContentType="application/json",
        )

    def get_metadata(self, category: str, item_id: str) -> dict | None:
        key = f"metadata/{category}/{item_id}.json"
        try:
            response = self.client.get_object(Bucket=self.bucket, Key=key)
            return json.loads(response["Body"].read())
        except ClientError:
            return None

    def list_metadata(self, category: str) -> list:
        prefix = f"metadata/{category}/"
        try:
            response = self.client.list_objects_v2(Bucket=self.bucket, Prefix=prefix)
            items = []
            for obj in response.get("Contents", []):
                data = self.client.get_object(Bucket=self.bucket, Key=obj["Key"])
                items.append(json.loads(data["Body"].read()))
            return items
        except ClientError:
            return []

    def delete_metadata(self, category: str, item_id: str):
        self.delete_file(f"metadata/{category}/{item_id}.json")
