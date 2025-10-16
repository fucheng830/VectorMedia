# VectorMedia 启动问题解决方案

## 快速解决端口冲突

### 方案1：使用简化启动脚本（推荐）

1. **运行简化启动脚本**：
   ```cmd
   scripts\simple_start.bat
   ```

2. **复制环境配置**：
   ```cmd
   copy .env.example .env
   ```

3. **初始化数据库**：
   ```cmd
   python database\init_db.py
   ```

### 方案2：使用Python启动脚本

1. **运行Python启动脚本**（自动检测端口冲突）：
   ```cmd
   python scripts\start_dev.py
   ```

### 方案3：手动启动

1. **停止冲突服务**：
   ```cmd
   docker-compose -f docker-compose.dev.yml down
   ```

2. **使用简化配置启动**：
   ```cmd
   docker-compose -f docker-compose.simple.yml up -d
   ```

## 服务端口说明

使用以下端口避免冲突：
- **PostgreSQL**: 5433 (默认5432可能被占用)
- **MinIO API**: 9002 (默认9000可能被占用) 
- **MinIO Console**: 9001
- **Redis**: 6380 (默认6379可能被占用)

## 服务访问信息

### 数据库连接
```
Host: localhost
Port: 5433
Database: vectormedia_dev
Username: postgres
Password: postgres123
```

### MinIO对象存储
- **API**: http://localhost:9002
- **Web Console**: http://localhost:9001
- **用户名**: minioadmin
- **密码**: minioadmin123

### Redis缓存
```
Host: localhost
Port: 6380
Password: redis123
```

## 常见问题解决

### 1. 端口被占用
如果仍有端口冲突，可以：
- 检查端口占用：`netstat -ano | findstr :5433`
- 停止占用进程或修改端口配置

### 2. Docker启动失败
```cmd
# 重置Docker环境
docker system prune -f
docker-compose -f docker-compose.simple.yml up -d --force-recreate
```

### 3. 编码问题
Windows下如果遇到中文乱码：
```cmd
chcp 65001
```

## 验证服务状态

```cmd
# 检查容器状态
docker-compose -f docker-compose.simple.yml ps

# 检查服务健康状态
docker-compose -f docker-compose.simple.yml logs
```

## 下一步操作

1. **启动基础服务** ✅
2. **初始化数据库**：`python database\init_db.py`
3. **启动后端**：`cd backend && pip install -r requirements.txt && uvicorn app.main:app --reload`
4. **启动前端**：`cd frontend && npm install && npm start`

---

如果遇到其他问题，请检查：
1. Docker Desktop是否正常运行
2. 防火墙是否阻止端口访问
3. 是否有足够的磁盘空间