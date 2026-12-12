import os
from typing import Any, BinaryIO
import boto3


class S3Storage:
    bucket: str
    client: Any

    def __init__(self) -> None:
        endpoint_url: str = os.getenv("BOTO_URL", "http://localhost:3900")
        access_key: str | None = os.getenv("BOTO_ACCESS_KEY")
        secret_key: str | None = os.getenv("BOTO_SECRET_KEY")
        region_name: str = os.getenv("BOTO_REGION", "garage")

        self.bucket = os.getenv("BUCKET_NAME", "hikepoint")
        self.client = boto3.client(
            "s3",
            endpoint_url=endpoint_url,
            aws_access_key_id=access_key,
            aws_secret_access_key=secret_key,
            region_name=region_name,
        )

    def upload(self, file_obj: BinaryIO, key: str | None = None) -> str:
        raw_name: str | None = getattr(file_obj, "name", None)
        object_key: str | None = key or raw_name

        if not object_key:
            raise ValueError("Se debe proporcionar un 'key' o un archivo con atributo 'name'.")

        content_type: str = getattr(file_obj, "content_type", "application/octet-stream")
        extra_args: dict[str, str] = {"ContentType": content_type}

        self.client.upload_fileobj(
            Fileobj=file_obj,
            Bucket=self.bucket,
            Key=object_key,
            ExtraArgs=extra_args,
        )
        return object_key

    def download(self, key: str) -> bytes:
        response: dict[str, Any] = self.client.get_object(Bucket=self.bucket, Key=key)
        body: Any = response["Body"]
        data: bytes = body.read()
        return data
