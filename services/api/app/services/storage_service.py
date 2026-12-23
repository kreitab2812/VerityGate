from datetime import timedelta
from urllib.parse import urlsplit
import os
import uuid
import mimetypes
from minio import Minio
from app.core.config import settings

minio_client = Minio(
    settings.MINIO_URL,
    access_key=settings.MINIO_ACCESS_KEY,
    secret_key=settings.MINIO_SECRET_KEY,
    secure=False
)

def upload_image_to_minio(file_path: str, prefix: str = "images") -> str | None:
    try:
        # Kiem tra xem file tam thoi co that su ton tai khong
        if not os.path.exists(file_path):
            print(f"[-] Khong tim thay file de upload: {file_path}", flush=True)
            return None

        found = minio_client.bucket_exists(settings.BUCKET_NAME)
        if not found:
            minio_client.make_bucket(settings.BUCKET_NAME)
            print(f"[*] Da tao moi bucket '{settings.BUCKET_NAME}' tren MinIO", flush=True)

        # Tao ten file ngau nhien de tranh trung lap bi de mat anh cu
        file_extension = os.path.splitext(file_path)[1]
        if not file_extension:
            file_extension = ".jpg" 
            
        object_name = f"{prefix}/{uuid.uuid4().hex}{file_extension}"
        
        # Tu dong nhan dien loai file
        content_type, _ = mimetypes.guess_type(file_path)
        if not content_type:
            content_type = "image/jpeg"
        
        # Upload len MinIO
        minio_client.fput_object(
            bucket_name=settings.BUCKET_NAME,
            object_name=object_name,
            file_path=file_path,
            content_type=content_type
        )
        
        return f"{settings.MINIO_PUBLIC_URL.rstrip('/')}/{settings.BUCKET_NAME}/{object_name}"
    except Exception as e:
        print(f"[-] Loi khi upload anh len MinIO: {e}", flush=True)
        return None


def image_link(url: str | None) -> str | None:
    """Sign links on read so the database never stores expiring credentials."""
    if not url:
        return None
    path = urlsplit(url).path
    prefix = f"/{settings.BUCKET_NAME}/"
    if not path.startswith(prefix):
        return url
    endpoint = urlsplit(settings.MINIO_PUBLIC_URL)
    signer = Minio(
        endpoint.netloc,
        access_key=settings.MINIO_ACCESS_KEY,
        secret_key=settings.MINIO_SECRET_KEY,
        secure=endpoint.scheme == "https",
        region="us-east-1",
    )
    return signer.presigned_get_object(
        settings.BUCKET_NAME, path[len(prefix):], expires=timedelta(minutes=10)
    )
