@echo off
chcp 65001 >nul
REM VectorMedia 项目启动脚本 (Windows)

echo [INFO] 启动 VectorMedia 开发环境...

REM 检查Docker是否安装
docker --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker 未安装，请先安装 Docker Desktop
    pause
    exit /b 1
)

docker-compose --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker Compose 未安装，请先安装 Docker Compose
    pause
    exit /b 1
)

REM 检查.env文件
if not exist ".env" (
    echo [INFO] 复制环境变量配置文件...
    copy .env.example .env
    echo [WARNING] 请检查并修改 .env 文件中的配置
)

REM 创建必要的目录
echo [INFO] 创建必要的目录...
if not exist "database\migrations" mkdir "database\migrations"
if not exist "deployment\nginx" mkdir "deployment\nginx"
if not exist "logs" mkdir "logs"

REM 检查端口占用情况
echo [INFO] 检查端口占用情况...
netstat -ano | findstr :5432 >nul
if not errorlevel 1 (
    echo [WARNING] 端口 5432 已被占用，尝试使用其他端口...
    set POSTGRES_PORT=5433
) else (
    set POSTGRES_PORT=5432
)

netstat -ano | findstr :9000 >nul
if not errorlevel 1 (
    echo [WARNING] 端口 9000 已被占用，尝试使用其他端口...
    set MINIO_PORT=9001
) else (
    set MINIO_PORT=9000
)

REM 启动基础服务
echo [INFO] 启动基础服务 (PostgreSQL, MinIO, Redis)...
set POSTGRES_PORT=%POSTGRES_PORT% && docker-compose -f docker-compose.dev.yml up -d

REM 等待服务启动
echo [INFO] 等待服务启动...
timeout /t 15 /nobreak >nul

REM 检查服务健康状态
echo [INFO] 检查服务状态...
if exist "scripts\health_check.py" (
    python scripts\health_check.py
) else (
    echo [WARNING] 健康检查脚本不存在，跳过检查
)

echo [SUCCESS] 开发环境启动完成！
echo.
echo [INFO] 服务访问地址：
echo   - PostgreSQL: localhost:%POSTGRES_PORT%
echo   - MinIO API: http://localhost:9000
echo   - MinIO Console: http://localhost:9001
echo   - Redis: localhost:6379
echo.
echo [INFO] 后续步骤：
echo   1. 初始化数据库: python database\init_db.py
echo   2. 启动后端服务: cd backend ^&^& uvicorn app.main:app --reload
echo   3. 启动前端服务: cd frontend ^&^& npm start
echo.
echo [TIP] 如果遇到端口冲突，请检查上述端口信息

pause