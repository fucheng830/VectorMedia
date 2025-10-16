# VectorMedia 项目启动指南

## 🚀 快速开始

### 环境要求
- **Docker**: >= 20.0
- **Docker Compose**: >= 2.0
- **Node.js**: >= 18.0 (用于前端开发)
- **Python**: >= 3.11 (用于后端开发)

### 1. 项目初始化

```bash
# 克隆项目
git clone <your-repo-url>
cd VectorMedia

# 复制环境变量配置
cp .env.example .env

# 编辑环境变量文件，根据需要修改配置
# 建议修改密码和密钥等敏感信息
```

### 2. 启动开发环境

#### 方式一：一键启动（推荐）

**Windows:**
```cmd
scripts\start_dev.bat
```

**Linux/macOS:**
```bash
chmod +x scripts/start_dev.sh
./scripts/start_dev.sh
```

#### 方式二：分步启动

**1. 启动基础服务**
```bash
# 启动 PostgreSQL, MinIO, Redis
docker-compose -f docker-compose.dev.yml up -d

# 检查服务状态
docker-compose -f docker-compose.dev.yml ps
```

**2. 初始化数据库**
```bash
# 安装Python依赖
cd backend
pip install -r requirements.txt

# 初始化数据库
python ../database/init_db.py
```

**3. 启动后端服务**
```bash
# 在backend目录下
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**4. 启动前端服务**
```bash
# 在frontend目录下
npm install
npm start
```

### 3. 访问应用

- **前端应用**: http://localhost:3000
- **后端API文档**: http://localhost:8000/docs
- **MinIO控制台**: http://localhost:9001 (minioadmin/minioadmin123)
- **数据库**: localhost:5432 (postgres/postgres123)

### 4. 默认账户

- **管理员账户**: admin / admin123

## 🛠️ 开发指南

### 后端开发

```bash
cd backend

# 安装依赖
pip install -r requirements.txt

# 启动开发服务器
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 运行测试
pytest

# 代码格式化
black app/
isort app/
```

### 前端开发

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm start

# 构建生产版本
npm run build

# 运行测试
npm test

# 代码检查和格式化
npm run lint
npm run format
```

### 数据库操作

```bash
# 连接数据库
docker-compose exec postgres psql -U postgres -d vectormedia

# 查看表结构
\dt

# 重新初始化数据库
python database/init_db.py
```

## 📁 项目结构详解

```
VectorMedia/
├── backend/                 # 后端Python应用
│   ├── app/
│   │   ├── api/            # API路由
│   │   ├── core/           # 核心配置
│   │   ├── models/         # 数据模型
│   │   ├── services/       # 业务逻辑
│   │   ├── schemas/        # Pydantic模式
│   │   └── utils/          # 工具函数
│   ├── tests/              # 测试文件
│   ├── Dockerfile          # Docker配置
│   └── requirements.txt    # Python依赖
├── frontend/               # 前端React应用
│   ├── src/
│   │   ├── components/     # React组件
│   │   ├── pages/          # 页面组件
│   │   ├── services/       # API服务
│   │   ├── store/          # Redux状态管理
│   │   ├── theme/          # MUI主题配置
│   │   └── utils/          # 工具函数
│   ├── public/             # 静态资源
│   ├── Dockerfile          # Docker配置
│   └── package.json        # npm依赖
├── database/               # 数据库相关
│   ├── init.sql            # 数据库初始化脚本
│   ├── migrations/         # 数据库迁移
│   └── init_db.py          # 数据库初始化工具
├── deployment/             # 部署配置
│   ├── docker-compose.yml  # 生产环境配置
│   ├── docker-compose.dev.yml # 开发环境配置
│   └── nginx/              # Nginx配置
├── scripts/                # 辅助脚本
│   ├── start_dev.sh        # Linux/macOS启动脚本
│   ├── start_dev.bat       # Windows启动脚本
│   └── health_check.py     # 服务健康检查
└── docs/                   # 项目文档
```

## 🔧 常见问题解决

### 1. 服务启动失败

**检查端口占用:**
```bash
# Windows
netstat -ano | findstr :5432
netstat -ano | findstr :8000
netstat -ano | findstr :3000

# Linux/macOS
lsof -i :5432
lsof -i :8000
lsof -i :3000
```

**重启服务:**
```bash
docker-compose down
docker-compose -f docker-compose.dev.yml up -d
```

### 2. 数据库连接失败

```bash
# 检查数据库容器状态
docker-compose ps

# 查看数据库日志
docker-compose logs postgres

# 重新初始化数据库
docker-compose exec postgres psql -U postgres -c "DROP DATABASE IF EXISTS vectormedia; CREATE DATABASE vectormedia;"
python database/init_db.py
```

### 3. 前端依赖安装失败

```bash
# 清除npm缓存
npm cache clean --force

# 删除node_modules重新安装
cd frontend
rm -rf node_modules package-lock.json
npm install
```

### 4. 后端依赖安装失败

```bash
# 使用国内镜像源
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple/

# 或使用虚拟环境
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/macOS
source venv/bin/activate

pip install -r requirements.txt
```

## 📋 功能开发状态

- ✅ 项目基础架构
- ✅ Docker开发环境
- ✅ 数据库设计和初始化
- ✅ 用户认证系统
- ✅ 文件上传和管理API
- ✅ 前端基础框架
- ⏳ 向量特征提取
- ⏳ 向量检索功能
- ⏳ 前端UI组件
- ⏳ 文件夹管理
- ⏳ 系统管理功能

## 🎯 下一步开发计划

1. **完善特征提取服务**
   - 集成CLIP模型
   - 实现图片特征提取
   - 实现视频关键帧提取

2. **开发向量检索功能**
   - 实现相似性搜索算法
   - 优化检索性能
   - 添加检索结果排序

3. **完善前端界面**
   - 实现文件上传组件
   - 开发媒体展示网格
   - 添加搜索界面

4. **系统优化**
   - 添加缓存机制
   - 实现任务队列
   - 性能监控和日志

## 📞 技术支持

如遇到问题，请检查：
1. 环境变量配置是否正确
2. 所有服务是否正常启动
3. 网络连接是否正常

如问题仍未解决，请创建Issue或联系开发团队。