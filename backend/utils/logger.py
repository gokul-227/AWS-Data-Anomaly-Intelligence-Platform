import os
import uuid
import boto3
from datetime import datetime

class DynamoDBLogger:
    def __init__(self):
        self.table_name = os.getenv("DYNAMODB_LOG_TABLE")
        self.sns_topic_arn = os.getenv("SNS_TOPIC_ARN")
        self.dynamodb = boto3.resource("dynamodb")
        self.sns = boto3.client("sns")
        self.table = self.dynamodb.Table(self.table_name) if self.table_name else None

    def log(self, level, message, details=None):
        if not self.table:
            print(f"[{level}] {message}")
            return

        log_item = {
            "log_id": str(uuid.uuid4()),
            "timestamp": datetime.utcnow().isoformat(),
            "level": level,
            "message": message,
            "details": details or {}
        }
        
        try:
            self.table.put_item(Item=log_item)
            if level == "ERROR":
                self.sns.publish(
                    TopicArn=self.sns_topic_arn,
                    Subject=f"ALERT: System Error in {os.getenv('PROJECT_PREFIX', 'AWS-AI-Project')}",
                    Message=f"Level: {level}\nMessage: {message}\nTimestamp: {log_item['timestamp']}\nDetails: {details}"
                )
        except Exception as e:
            print(f"Failed to write log: {e}")

logger = DynamoDBLogger()
