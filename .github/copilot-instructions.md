# VectorMedia AI编程助手指南

## 项目概述
VectorMedia 是一个集成 MinIO 对象存储与 pgvector 数据库的多媒体向量检索系统，用于基于内容的媒体检索。系统采用 FastAPI 后端、React 前端，基于 Docker 部署。

## 架构模式

### 核心服务集成
- **存储层**: MinIO 三个存储桶 (`raw-media`, `processed-media`, `thumbnails`)
- **向量数据库**: PostgreSQL + pgvector 扩展，支持 512 维相似度搜索
- **特征提取**: 使用 CLIP 模型进行跨模态图像/视频嵌入
- **异步处理**: 媒体处理和向量提取的后台任务

### 项目结构
- `backend/app/` - FastAPI 应用的分层架构:
  - `api/api_v1/endpoints/` - 按领域分组的路由处理器
  - `models/` - 集成 pgvector 的 SQLAlchemy 模型
  - `services/` - 使用 async/await 模式的业务逻辑层
  - `core/` - 配置和数据库设置
- `frontend/src/` - React/TypeScript 与 Redux 状态管理
- `database/` - pgvector 设置的 SQL 模式和迁移

## 开发工作流

### 环境设置
使用 `scripts/start_dev.py` 进行开发 - 自动处理端口冲突:
```bash
python scripts/start_dev.py  # 自动检测空闲端口
```
或手动 Docker 设置:
```bash
docker-compose -f docker-compose.simple.yml up -d  # 使用备用端口
```

### 数据库操作
- 初始设置: `python database/init_db.py`
- 向量索引: 仅在插入 1000+ 向量后创建 (参见 `migrations/001_add_vector_indexes.sql`)
- pgvector 需要特定索引类型: `ivfflat` 与 `lists` 参数

## 关键模式

### 向量操作
```python
# 向量相似度搜索模式 (app/models/vector.py)
# pgvector 列始终使用 Vector(512)
vector = Column(Vector(512), nullable=False)

# 服务层处理异步向量操作
async def search_similar(self, query_vector, limit=10):
    # 使用余弦相似度: vector <=> query_vector
```

### 媒体处理流水线
1. 上传到 MinIO → 创建 `MediaFile` 记录，状态为 `'uploaded'`
2. 后台处理 → 提取特征 → 创建 `Vector` 记录
3. 更新 `MediaFile.status='ready'` 并关联 `vector_id`

### 配置管理
所有设置在 `core/config.py` 中使用 Pydantic `BaseSettings`:
- 从 `.env` 文件获取环境变量
- 类型验证和默认值
- MinIO/数据库/Redis 连接字符串

### API 路由组织
在 `api/api_v1/endpoints/` 中按领域分组的路由:
- `/auth` - JWT 认证
- `/media` - 文件上传/管理  
- `/search` - 向量相似度搜索
- `/folders` - 文件组织
- `/admin` - 系统管理

### 前端状态管理
Redux Toolkit 模式:
- `store/slices/` - 基于功能的状态切片
- `services/` - TypeScript API 客户端
- 使用 `ProtectedRoute` 组件的受保护路由

## 开发指南

### 添加新端点
1. 在相应的 `endpoints/` 文件中创建处理器
2. 将路由添加到 `api/api_v1/api.py`
3. 更新前端 `services/` 进行 API 集成

### 数据库模式变更
1. 更新 `models/` 中的 SQLAlchemy 模型
2. 在 `database/migrations/` 中创建迁移 SQL
3. 向量索引需要最小数据阈值

### MinIO 集成
使用 `utils/minio_client.py` 包装器:
- 使用 ThreadPoolExecutor 的异步操作
- 自动创建存储桶
- S3Error 异常的错误处理

## 部署说明
- 针对不同环境的三种 Docker Compose 配置
- pgvector 需要 `pgvector/pgvector:pg15` 镜像
- MinIO 需要容器编排的健康检查
- 向量索引在部署后数据插入完成后创建