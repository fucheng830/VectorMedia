from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi import UploadFile
from typing import Optional, List, AsyncGenerator
import os
import uuid
import aiofiles
from pathlib import Path

from app.models.media_file import MediaFile
from app.schemas.media import MediaFileCreate, MediaFileUpdate
from app.core.config import settings
from app.utils.minio_client import MinIOClient
from app.utils.file_utils import FileUtils


class MediaService:
    """媒体文件服务类"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.minio_client = MinIOClient()
        self.file_utils = FileUtils()
    
    async def upload_file(
        self, 
        file: UploadFile, 
        user_id: int,
        folder_id: Optional[int] = None
    ) -> MediaFile:
        """上传媒体文件"""
        
        # 验证文件类型和大小
        await self.file_utils.validate_file(file)
        
        # 生成唯一文件名
        file_extension = Path(file.filename).suffix.lower()
        unique_filename = f"{uuid.uuid4()}{file_extension}"
        
        # 确定文件类型
        file_type = self.file_utils.get_file_type(file.content_type)
        
        # 构建存储路径
        file_path = f"{user_id}/{file_type}/{unique_filename}"
        
        try:
            # 上传到MinIO
            file_content = await file.read()
            await self.minio_client.upload_file(
                bucket=settings.MINIO_BUCKET_RAW_MEDIA,
                object_name=file_path,
                data=file_content,
                content_type=file.content_type
            )
            
            # 获取文件元数据
            metadata = await self.file_utils.extract_metadata(file_content, file.content_type)
            
            # 创建数据库记录
            media_file = MediaFile(
                user_id=user_id,
                file_name=unique_filename,
                original_name=file.filename,
                file_path=file_path,
                file_type=file_type,
                file_format=file_extension[1:],  # 去掉点号
                file_size=len(file_content),
                width=metadata.get('width'),
                height=metadata.get('height'),
                duration=metadata.get('duration'),
                metadata=metadata,
                status="uploaded"
            )
            
            self.db.add(media_file)
            await self.db.commit()
            await self.db.refresh(media_file)
            
            return media_file
            
        except Exception as e:
            await self.db.rollback()
            raise Exception(f"Failed to upload file: {str(e)}")
    
    async def get_file_by_id(self, file_id: int) -> Optional[MediaFile]:
        """根据ID获取媒体文件"""
        result = await self.db.execute(
            select(MediaFile).where(MediaFile.id == file_id)
        )
        return result.scalar_one_or_none()
    
    async def get_user_files(
        self,
        user_id: int,
        skip: int = 0,
        limit: int = 50,
        file_type: Optional[str] = None,
        folder_id: Optional[int] = None
    ) -> List[MediaFile]:
        """获取用户的媒体文件列表"""
        query = select(MediaFile).where(MediaFile.user_id == user_id)
        
        if file_type:
            query = query.where(MediaFile.file_type == file_type)
        
        # TODO: 添加文件夹过滤
        
        query = query.offset(skip).limit(limit).order_by(MediaFile.created_at.desc())
        
        result = await self.db.execute(query)
        return result.scalars().all()
    
    async def update_file(self, file_id: int, file_update: MediaFileUpdate) -> Optional[MediaFile]:
        """更新媒体文件信息"""
        media_file = await self.get_file_by_id(file_id)
        if not media_file:
            return None
        
        # 更新字段
        for field, value in file_update.dict(exclude_unset=True).items():
            setattr(media_file, field, value)
        
        await self.db.commit()
        await self.db.refresh(media_file)
        
        return media_file
    
    async def delete_file(self, file_id: int) -> bool:
        """删除媒体文件"""
        media_file = await self.get_file_by_id(file_id)
        if not media_file:
            return False
        
        try:
            # 从MinIO删除文件
            await self.minio_client.delete_file(
                bucket=settings.MINIO_BUCKET_RAW_MEDIA,
                object_name=media_file.file_path
            )
            
            # 删除缩略图
            if media_file.thumbnail_path:
                await self.minio_client.delete_file(
                    bucket=settings.MINIO_BUCKET_THUMBNAILS,
                    object_name=media_file.thumbnail_path
                )
            
            # 从数据库删除
            await self.db.delete(media_file)
            await self.db.commit()
            
            return True
            
        except Exception as e:
            await self.db.rollback()
            raise Exception(f"Failed to delete file: {str(e)}")
    
    async def get_file_stream(self, file_path: str) -> AsyncGenerator[bytes, None]:
        """获取文件流"""
        return await self.minio_client.get_file_stream(
            bucket=settings.MINIO_BUCKET_RAW_MEDIA,
            object_name=file_path
        )
    
    async def extract_features(self, file_id: int):
        """提取文件特征（异步任务）"""
        # TODO: 实现特征提取逻辑
        pass