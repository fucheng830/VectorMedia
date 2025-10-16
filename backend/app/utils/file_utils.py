from fastapi import UploadFile, HTTPException
from PIL import Image
import cv2
import json
from typing import Dict, Any
import io

from app.core.config import settings


class FileUtils:
    """文件处理工具类"""
    
    @staticmethod
    async def validate_file(file: UploadFile):
        """验证文件"""
        # 检查文件大小
        if hasattr(file, 'size') and file.size > settings.MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413, 
                detail=f"File too large. Maximum size is {settings.MAX_FILE_SIZE} bytes"
            )
        
        # 检查文件类型
        if file.content_type not in (settings.ALLOWED_IMAGE_TYPES + settings.ALLOWED_VIDEO_TYPES):
            raise HTTPException(
                status_code=400,
                detail=f"File type {file.content_type} not allowed"
            )
    
    @staticmethod
    def get_file_type(content_type: str) -> str:
        """根据MIME类型确定文件类型"""
        if content_type in settings.ALLOWED_IMAGE_TYPES:
            return "image"
        elif content_type in settings.ALLOWED_VIDEO_TYPES:
            return "video"
        else:
            raise ValueError(f"Unsupported content type: {content_type}")
    
    @staticmethod
    async def extract_metadata(file_content: bytes, content_type: str) -> Dict[str, Any]:
        """提取文件元数据"""
        metadata = {
            "content_type": content_type,
            "size": len(file_content)
        }
        
        try:
            if content_type in settings.ALLOWED_IMAGE_TYPES:
                metadata.update(FileUtils._extract_image_metadata(file_content))
            elif content_type in settings.ALLOWED_VIDEO_TYPES:
                metadata.update(FileUtils._extract_video_metadata(file_content))
                
        except Exception as e:
            metadata["extraction_error"] = str(e)
        
        return metadata
    
    @staticmethod
    def _extract_image_metadata(file_content: bytes) -> Dict[str, Any]:
        """提取图片元数据"""
        try:
            image = Image.open(io.BytesIO(file_content))
            
            metadata = {
                "width": image.width,
                "height": image.height,
                "format": image.format,
                "mode": image.mode
            }
            
            # 提取EXIF信息
            if hasattr(image, '_getexif') and image._getexif():
                exif = image._getexif()
                metadata["exif"] = exif
            
            return metadata
            
        except Exception as e:
            return {"error": f"Failed to extract image metadata: {str(e)}"}
    
    @staticmethod
    def _extract_video_metadata(file_content: bytes) -> Dict[str, Any]:
        """提取视频元数据"""
        try:
            # 将字节数据写入临时文件
            import tempfile
            import os
            
            with tempfile.NamedTemporaryFile(delete=False, suffix='.mp4') as temp_file:
                temp_file.write(file_content)
                temp_file_path = temp_file.name
            
            try:
                # 使用OpenCV读取视频信息
                cap = cv2.VideoCapture(temp_file_path)
                
                metadata = {
                    "width": int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
                    "height": int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
                    "fps": cap.get(cv2.CAP_PROP_FPS),
                    "frame_count": int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
                }
                
                # 计算时长
                if metadata["fps"] > 0:
                    metadata["duration"] = int(metadata["frame_count"] / metadata["fps"])
                
                cap.release()
                
                return metadata
                
            finally:
                # 清理临时文件
                os.unlink(temp_file_path)
                
        except Exception as e:
            return {"error": f"Failed to extract video metadata: {str(e)}"}
    
    @staticmethod
    def generate_thumbnail(file_content: bytes, content_type: str, max_size: tuple = (200, 200)) -> bytes:
        """生成缩略图"""
        try:
            if content_type in settings.ALLOWED_IMAGE_TYPES:
                return FileUtils._generate_image_thumbnail(file_content, max_size)
            elif content_type in settings.ALLOWED_VIDEO_TYPES:
                return FileUtils._generate_video_thumbnail(file_content, max_size)
            else:
                raise ValueError(f"Unsupported content type for thumbnail: {content_type}")
                
        except Exception as e:
            raise Exception(f"Failed to generate thumbnail: {str(e)}")
    
    @staticmethod
    def _generate_image_thumbnail(file_content: bytes, max_size: tuple) -> bytes:
        """生成图片缩略图"""
        image = Image.open(io.BytesIO(file_content))
        image.thumbnail(max_size, Image.Resampling.LANCZOS)
        
        # 转换为RGB（去除透明度）
        if image.mode in ("RGBA", "P"):
            image = image.convert("RGB")
        
        # 保存为JPEG
        output = io.BytesIO()
        image.save(output, format="JPEG", quality=85)
        
        return output.getvalue()
    
    @staticmethod
    def _generate_video_thumbnail(file_content: bytes, max_size: tuple) -> bytes:
        """生成视频缩略图"""
        import tempfile
        import os
        
        with tempfile.NamedTemporaryFile(delete=False, suffix='.mp4') as temp_file:
            temp_file.write(file_content)
            temp_file_path = temp_file.name
        
        try:
            cap = cv2.VideoCapture(temp_file_path)
            
            # 跳到视频中间位置
            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            middle_frame = frame_count // 2
            cap.set(cv2.CAP_PROP_POS_FRAMES, middle_frame)
            
            ret, frame = cap.read()
            cap.release()
            
            if not ret:
                raise Exception("Could not read frame from video")
            
            # 转换BGR到RGB
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # 转换为PIL图像并生成缩略图
            image = Image.fromarray(frame_rgb)
            image.thumbnail(max_size, Image.Resampling.LANCZOS)
            
            # 保存为JPEG
            output = io.BytesIO()
            image.save(output, format="JPEG", quality=85)
            
            return output.getvalue()
            
        finally:
            os.unlink(temp_file_path)