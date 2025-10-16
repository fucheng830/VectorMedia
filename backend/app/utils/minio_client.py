from minio import Minio
from minio.error import S3Error
from typing import AsyncGenerator, Any
import asyncio
from concurrent.futures import ThreadPoolExecutor
import io

from app.core.config import settings


class MinIOClient:
    """MinIO客户端封装类"""
    
    def __init__(self):
        self.client = Minio(
            endpoint=settings.MINIO_ENDPOINT,
            access_key=settings.MINIO_ACCESS_KEY,
            secret_key=settings.MINIO_SECRET_KEY,
            secure=settings.MINIO_SECURE
        )
        self.executor = ThreadPoolExecutor(max_workers=10)
        
        # 初始化时创建必要的桶
        asyncio.create_task(self._ensure_buckets())
    
    async def _ensure_buckets(self):
        """确保必要的桶存在"""
        buckets = [
            settings.MINIO_BUCKET_RAW_MEDIA,
            settings.MINIO_BUCKET_PROCESSED_MEDIA,
            settings.MINIO_BUCKET_THUMBNAILS
        ]
        
        for bucket in buckets:
            await self._ensure_bucket_exists(bucket)
    
    async def _ensure_bucket_exists(self, bucket_name: str):
        """确保桶存在"""
        try:
            loop = asyncio.get_event_loop()
            exists = await loop.run_in_executor(
                self.executor,
                self.client.bucket_exists,
                bucket_name
            )
            
            if not exists:
                await loop.run_in_executor(
                    self.executor,
                    self.client.make_bucket,
                    bucket_name
                )
                print(f"✅ Created MinIO bucket: {bucket_name}")
            
        except S3Error as e:
            print(f"❌ Error ensuring bucket {bucket_name}: {e}")
    
    async def upload_file(
        self, 
        bucket: str, 
        object_name: str, 
        data: bytes,
        content_type: str = "application/octet-stream"
    ):
        """上传文件"""
        try:
            loop = asyncio.get_event_loop()
            data_stream = io.BytesIO(data)
            
            await loop.run_in_executor(
                self.executor,
                self.client.put_object,
                bucket,
                object_name,
                data_stream,
                len(data),
                content_type
            )
            
        except S3Error as e:
            raise Exception(f"Failed to upload file to MinIO: {e}")
    
    async def download_file(self, bucket: str, object_name: str) -> bytes:
        """下载文件"""
        try:
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                self.executor,
                self.client.get_object,
                bucket,
                object_name
            )
            
            data = response.data
            response.close()
            response.release_conn()
            
            return data
            
        except S3Error as e:
            raise Exception(f"Failed to download file from MinIO: {e}")
    
    async def get_file_stream(self, bucket: str, object_name: str) -> AsyncGenerator[bytes, None]:
        """获取文件流"""
        try:
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                self.executor,
                self.client.get_object,
                bucket,
                object_name
            )
            
            try:
                while True:
                    chunk = response.read(8192)  # 8KB chunks
                    if not chunk:
                        break
                    yield chunk
            finally:
                response.close()
                response.release_conn()
                
        except S3Error as e:
            raise Exception(f"Failed to stream file from MinIO: {e}")
    
    async def delete_file(self, bucket: str, object_name: str):
        """删除文件"""
        try:
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(
                self.executor,
                self.client.remove_object,
                bucket,
                object_name
            )
            
        except S3Error as e:
            raise Exception(f"Failed to delete file from MinIO: {e}")
    
    async def get_file_info(self, bucket: str, object_name: str) -> Any:
        """获取文件信息"""
        try:
            loop = asyncio.get_event_loop()
            stat = await loop.run_in_executor(
                self.executor,
                self.client.stat_object,
                bucket,
                object_name
            )
            
            return {
                "size": stat.size,
                "last_modified": stat.last_modified,
                "content_type": stat.content_type,
                "etag": stat.etag
            }
            
        except S3Error as e:
            raise Exception(f"Failed to get file info from MinIO: {e}")
    
    async def generate_presigned_url(
        self, 
        bucket: str, 
        object_name: str, 
        expires_in_seconds: int = 3600
    ) -> str:
        """生成预签名URL"""
        try:
            loop = asyncio.get_event_loop()
            url = await loop.run_in_executor(
                self.executor,
                self.client.presigned_get_object,
                bucket,
                object_name,
                expires_in_seconds
            )
            
            return url
            
        except S3Error as e:
            raise Exception(f"Failed to generate presigned URL: {e}")