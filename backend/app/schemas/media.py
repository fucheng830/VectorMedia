from pydantic import BaseModel, validator
from typing import Optional, Dict, Any
from datetime import datetime


class MediaFileBase(BaseModel):
    """媒体文件基础模式"""
    file_name: str
    file_type: str
    file_format: str

    @validator('file_type')
    def file_type_must_be_valid(cls, v):
        if v not in ['image', 'video']:
            raise ValueError('File type must be "image" or "video"')
        return v


class MediaFileCreate(MediaFileBase):
    """媒体文件创建模式"""
    original_name: str
    file_path: str
    file_size: int
    width: Optional[int] = None
    height: Optional[int] = None
    duration: Optional[int] = None
    metadata: Optional[Dict[str, Any]] = None


class MediaFileUpdate(BaseModel):
    """媒体文件更新模式"""
    file_name: Optional[str] = None
    status: Optional[str] = None
    error_message: Optional[str] = None
    thumbnail_path: Optional[str] = None
    vector_id: Optional[str] = None

    @validator('status')
    def status_must_be_valid(cls, v):
        if v and v not in ['uploaded', 'processing', 'ready', 'failed']:
            raise ValueError('Status must be one of: uploaded, processing, ready, failed')
        return v


class MediaFileResponse(MediaFileBase):
    """媒体文件响应模式"""
    id: int
    user_id: int
    original_name: str
    file_path: str
    file_size: int
    width: Optional[int]
    height: Optional[int]
    duration: Optional[int]
    thumbnail_path: Optional[str]
    vector_id: Optional[str]
    status: str
    error_message: Optional[str]
    metadata: Optional[Dict[str, Any]]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class MediaFileStats(BaseModel):
    """媒体文件统计模式"""
    total_files: int
    total_images: int
    total_videos: int
    total_size: int
    status_counts: Dict[str, int]