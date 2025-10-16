from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Annotated
import asyncio

from app.core.database import get_db
from app.models.user import User
from app.api.api_v1.endpoints.auth import get_current_active_user
from app.schemas.media import MediaFileResponse, MediaFileCreate, MediaFileUpdate
from app.services.media_service import MediaService

router = APIRouter()


@router.post("/upload", response_model=MediaFileResponse)
async def upload_media_file(
    file: UploadFile = File(...),
    folder_id: Optional[int] = Form(None),
    current_user: Annotated[User, Depends(get_current_active_user)] = None,
    db: AsyncSession = Depends(get_db)
):
    """上传媒体文件"""
    media_service = MediaService(db)
    
    try:
        media_file = await media_service.upload_file(
            file=file,
            user_id=current_user.id,
            folder_id=folder_id
        )
        
        # 异步触发特征提取任务
        asyncio.create_task(media_service.extract_features(media_file.id))
        
        return media_file
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/", response_model=List[MediaFileResponse])
async def get_media_files(
    skip: int = 0,
    limit: int = 50,
    file_type: Optional[str] = None,
    folder_id: Optional[int] = None,
    current_user: Annotated[User, Depends(get_current_active_user)] = None,
    db: AsyncSession = Depends(get_db)
):
    """获取媒体文件列表"""
    media_service = MediaService(db)
    
    media_files = await media_service.get_user_files(
        user_id=current_user.id,
        skip=skip,
        limit=limit,
        file_type=file_type,
        folder_id=folder_id
    )
    
    return media_files


@router.get("/{file_id}", response_model=MediaFileResponse)
async def get_media_file(
    file_id: int,
    current_user: Annotated[User, Depends(get_current_active_user)] = None,
    db: AsyncSession = Depends(get_db)
):
    """获取指定媒体文件信息"""
    media_service = MediaService(db)
    
    media_file = await media_service.get_file_by_id(file_id)
    
    if not media_file:
        raise HTTPException(status_code=404, detail="File not found")
    
    # 检查权限
    if media_file.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not enough permissions")
    
    return media_file


@router.put("/{file_id}", response_model=MediaFileResponse)
async def update_media_file(
    file_id: int,
    file_update: MediaFileUpdate,
    current_user: Annotated[User, Depends(get_current_active_user)] = None,
    db: AsyncSession = Depends(get_db)
):
    """更新媒体文件信息"""
    media_service = MediaService(db)
    
    media_file = await media_service.get_file_by_id(file_id)
    
    if not media_file:
        raise HTTPException(status_code=404, detail="File not found")
    
    # 检查权限
    if media_file.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not enough permissions")
    
    updated_file = await media_service.update_file(file_id, file_update)
    return updated_file


@router.delete("/{file_id}")
async def delete_media_file(
    file_id: int,
    current_user: Annotated[User, Depends(get_current_active_user)] = None,
    db: AsyncSession = Depends(get_db)
):
    """删除媒体文件"""
    media_service = MediaService(db)
    
    media_file = await media_service.get_file_by_id(file_id)
    
    if not media_file:
        raise HTTPException(status_code=404, detail="File not found")
    
    # 检查权限
    if media_file.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not enough permissions")
    
    success = await media_service.delete_file(file_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="File not found")
    
    return {"message": "File deleted successfully"}


@router.get("/{file_id}/download")
async def download_media_file(
    file_id: int,
    current_user: Annotated[User, Depends(get_current_active_user)] = None,
    db: AsyncSession = Depends(get_db)
):
    """下载媒体文件"""
    media_service = MediaService(db)
    
    media_file = await media_service.get_file_by_id(file_id)
    
    if not media_file:
        raise HTTPException(status_code=404, detail="File not found")
    
    # 检查权限
    if media_file.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not enough permissions")
    
    try:
        file_stream = await media_service.get_file_stream(media_file.file_path)
        
        return StreamingResponse(
            file_stream,
            media_type="application/octet-stream",
            headers={
                "Content-Disposition": f"attachment; filename={media_file.original_name}"
            }
        )
    
    except Exception as e:
        raise HTTPException(status_code=404, detail="File not accessible")


@router.get("/{file_id}/thumbnail")
async def get_thumbnail(
    file_id: int,
    current_user: Annotated[User, Depends(get_current_active_user)] = None,
    db: AsyncSession = Depends(get_db)
):
    """获取文件缩略图"""
    media_service = MediaService(db)
    
    media_file = await media_service.get_file_by_id(file_id)
    
    if not media_file:
        raise HTTPException(status_code=404, detail="File not found")
    
    # 检查权限
    if media_file.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not enough permissions")
    
    if not media_file.thumbnail_path:
        raise HTTPException(status_code=404, detail="Thumbnail not available")
    
    try:
        thumbnail_stream = await media_service.get_file_stream(media_file.thumbnail_path)
        
        return StreamingResponse(
            thumbnail_stream,
            media_type="image/jpeg"
        )
    
    except Exception as e:
        raise HTTPException(status_code=404, detail="Thumbnail not accessible")