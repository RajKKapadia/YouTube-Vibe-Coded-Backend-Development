from functools import lru_cache
from typing import BinaryIO

from minio import Minio

from app.core.config import settings


class MinioStorageService:
    def __init__(self) -> None:
        self.client = Minio(
            endpoint=settings.minio_endpoint,
            access_key=settings.minio_access_key,
            secret_key=settings.minio_secret_key,
            secure=settings.minio_secure,
        )
        self.bucket = settings.minio_bucket

    def ensure_bucket(self) -> None:
        if not self.client.bucket_exists(self.bucket):
            self.client.make_bucket(self.bucket)

    def upload_file(self, object_key: str, file_data: BinaryIO, file_size: int, content_type: str) -> None:
        self.ensure_bucket()
        self.client.put_object(
            bucket_name=self.bucket,
            object_name=object_key,
            data=file_data,
            length=file_size,
            content_type=content_type,
        )

    def download_file(self, object_key: str, file_path: str) -> None:
        self.client.fget_object(bucket_name=self.bucket, object_name=object_key, file_path=file_path)

    def remove_file(self, object_key: str) -> None:
        self.client.remove_object(bucket_name=self.bucket, object_name=object_key)


@lru_cache
def get_storage_service() -> MinioStorageService:
    return MinioStorageService()
