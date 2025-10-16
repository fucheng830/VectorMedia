from fastapi import APIRouter

from app.api.api_v1.endpoints import auth, users, media, folders, search, admin

api_router = APIRouter()

# 认证相关路由
api_router.include_router(auth.router, prefix="/auth", tags=["认证"])

# 用户相关路由
api_router.include_router(users.router, prefix="/users", tags=["用户管理"])

# 媒体文件相关路由
api_router.include_router(media.router, prefix="/media", tags=["媒体文件"])

# 文件夹相关路由
api_router.include_router(folders.router, prefix="/folders", tags=["文件夹"])

# 检索相关路由
api_router.include_router(search.router, prefix="/search", tags=["向量检索"])

# 管理员相关路由
api_router.include_router(admin.router, prefix="/admin", tags=["系统管理"])