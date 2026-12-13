import os
from typing import Any
import boto3

class S3Storage:
    def __init__(self):
        self.bucket = os.getenv("BUCKET_NAME", "hikepoint")
        self.client = boto3.client(
            "s3",
            endpoint_url=os.getenv("BOTO_URL", "http://localhost:3900"),
            aws_access_key_id=os.getenv("BOTO_ACCESS_KEY"),
            aws_secret_access_key=os.getenv("BOTO_SECRET_KEY"),
            region_name=os.getenv("BOTO_REGION", "us-east-1"),
        )

    def upload(self, file_obj, key: str | None = None) -> str:
        object_key = key or file_obj.name

        self.client.upload_fileobj(
            Fileobj=file_obj,
            Bucket=self.bucket,
            Key=object_key,
            ExtraArgs={
                "ContentType": getattr(file_obj, "content_type", "application/octet-stream")
            },
        )
        return object_key

    def download(self, key: str) -> bytes:
        response = self.client.get_object(Bucket=self.bucket, Key=key)
        return response["Body"].read()

    def list_objects(self) -> list[dict[str, Any]]:
        response: dict[str, Any] = self.client.list_objects_v2(Bucket=self.bucket)
        contents: list[dict[str, Any]] = response.get("Contents", [])

        return [
            {
                "key": obj["Key"],
                "size": obj["Size"],
                "last_modified": obj["LastModified"].isoformat(),
            }
            for obj in contents
        ]
