# VectorMedia - 多媒体向量检索系统

## 项目概述

VectorMedia 是一个集成 MinIO 对象存储与 pgvector 向量数据库的多媒体管理系统，提供媒体文件的存储、预处理、特征提取、向量检索全流程解决方案。

## 技术栈

- **对象存储**: MinIO
- **向量数据库**: pgvector (PostgreSQL 扩展)
- **后端框架**: Python FastAPI
- **前端框架**: React
- **媒体处理**: OpenCV、FFmpeg
- **特征提取**: PyTorch/TensorFlow (预训练模型)
- **部署环境**: Docker & Docker Compose

## 项目结构

```
VectorMedia/
├── backend/                 # 后端API服务
│   ├── app/                # 应用主目录
│   │   ├── api/           # API路由
│   │   ├── core/          # 核心配置
│   │   ├── models/        # 数据模型
│   │   ├── services/      # 业务逻辑
│   │   └── utils/         # 工具函数
│   ├── tests/             # 测试文件
│   ├── Dockerfile         # Docker配置
│   └── requirements.txt   # Python依赖
├── frontend/              # 前端React应用
│   ├── src/              # 源代码
│   │   ├── components/   # 组件
│   │   ├── pages/        # 页面
│   │   ├── services/     # API服务
│   │   └── utils/        # 工具函数
│   ├── public/           # 静态资源
│   └── package.json      # npm依赖
├── database/             # 数据库相关
│   ├── migrations/       # 数据库迁移
│   ├── seeds/           # 初始数据
│   └── init.sql         # 初始化脚本
├── deployment/           # 部署配置
│   ├── docker-compose.yml
│   ├── k8s/             # Kubernetes配置
│   └── nginx/           # Nginx配置
├── docs/                # 项目文档
│   ├── api.md           # API文档
│   ├── deployment.md    # 部署文档
│   └── requirements.md  # 需求文档
└── README.md            # 项目说明
```

## 快速开始

### 1. 克隆项目
```bash
git clone <repository-url>
cd VectorMedia
```

### 2. 启动开发环境
```bash
# 启动所有服务
docker-compose up -d

# 查看服务状态
docker-compose ps
```

### 3. 初始化数据库
```bash
# 运行数据库迁移
docker-compose exec backend alembic upgrade head
```

### 4. 访问应用
- 前端应用: http://localhost:3000
- 后端API: http://localhost:8000
- MinIO控制台: http://localhost:9001
- 数据库: localhost:5432

## 功能特性

### 核心功能
- ✅ 用户注册与认证
- ✅ 媒体文件上传与管理
- ✅ 图片/视频特征提取
- ✅ 基于内容的相似性检索
- ✅ 文件夹组织管理
- ✅ 检索历史记录

### 技术特性
- 🚀 高性能向量检索 (pgvector)
- 🗄️ 海量文件存储 (MinIO)
- 🔄 异步任务处理 (Redis)
- 🐳 容器化部署 (Docker)
- 📊 系统监控与日志
- 🔒 完整的安全认证

## 开发指南

### 后端开发
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 前端开发
```bash
cd frontend
npm install
npm start
```

### 运行测试
```bash
# 后端测试
cd backend
pytest

# 前端测试
cd frontend
npm test
```

## API文档

开发环境下，可通过以下地址访问API文档：
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 部署

### 开发环境
使用 Docker Compose 进行一键部署:
```bash
docker-compose up -d
```

### 生产环境
支持 Kubernetes 部署，详见 `deployment/k8s/` 目录。

## 性能指标

- 图片上传响应时间: ≤ 2秒 (10MB以内)
- 视频上传响应时间: ≤ 5秒 (100MB以内)
- 向量检索响应时间: ≤ 500ms
- 并发用户支持: ≥ 100人
- 存储容量支持: ≥ 10TB

## 贡献

欢迎提交问题和改进建议。请确保:
1. 遵循代码规范
2. 编写测试用例
3. 更新相关文档

## 许可证

[MIT License](LICENSE)

## 联系方式

如有问题，请通过以下方式联系:
- 项目Issues: <repository-url>/issues
- 邮箱: your-email@example.com