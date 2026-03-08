import json
import os


def handler(event, context):
    return {
        "statusCode": 200,
        "headers": {
            "Content-Type": "application/json"
        },
        "body": json.dumps({
            "message": "Hello from Lambda",
            "environment": os.getenv("APP_ENV", "unknown"),
            "project": os.getenv("PROJECT_NAME", "unknown")
        })
    }