from typing import List, Optional
from pydantic import AnyHttpUrl, validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """应用配置类"""
    
    # 项目基本配置
    PROJECT_NAME: str = "VectorMedia"
    API_V1_STR: str = "/api/v1"
    ENVIRONMENT: str = "development"
    
    # 安全配置
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 1440  # 24小时
    
    # CORS配置
    BACKEND_CORS_ORIGINS: List[AnyHttpUrl] = []
    ALLOWED_HOSTS: List[str] = ["*"]
    
    @validator("BACKEND_CORS_ORIGINS", pre=True)
    def assemble_cors_origins(cls, v):
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)
    
    # 数据库配置
    DATABASE_URL: str
    
    # MinIO配置
    MINIO_ENDPOINT: str
    MINIO_ACCESS_KEY: str
    MINIO_SECRET_KEY: str
    MINIO_SECURE: bool = False
    MINIO_BUCKET_RAW_MEDIA: str = "raw-media"
    MINIO_BUCKET_PROCESSED_MEDIA: str = "processed-media"
    MINIO_BUCKET_THUMBNAILS: str = "thumbnails"
    
    # Redis配置
    REDIS_URL: str
    
    # 文件上传配置
    MAX_FILE_SIZE: int = 104857600  # 100MB
    ALLOWED_IMAGE_TYPES: List[str] = [
        "image/jpeg", "image/png", "image/webp", "image/gif"
    ]
    ALLOWED_VIDEO_TYPES: List[str] = [
        "video/mp4", "video/avi", "video/mov", "video/wmv"
    ]
    
    # 特征提取配置
    FEATURE_VECTOR_DIMENSION: int = 512
    FEATURE_MODEL_NAME: str = "clip-vit-base-patch32"
    VIDEO_FRAME_RATE: int = 1  # 每秒提取1帧
    
    # 日志配置
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# 创建全局配置实例
settings = Settings()