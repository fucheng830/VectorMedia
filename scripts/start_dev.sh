#!/bin/bash

# VectorMedia 项目启动脚本

set -e

echo "🚀 启动 VectorMedia 开发环境..."

# 检查Docker是否安装
if ! command -v docker &> /dev/null; then
    echo "❌ Docker 未安装，请先安装 Docker"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose 未安装，请先安装 Docker Compose"
    exit 1
fi

# 检查.env文件
if [ ! -f .env ]; then
    echo "📋 复制环境变量配置文件..."
    cp .env.example .env
    echo "⚠️  请检查并修改 .env 文件中的配置"
fi

# 创建必要的目录
echo "📁 创建必要的目录..."
mkdir -p database/migrations
mkdir -p deployment/nginx
mkdir -p logs

# 启动基础服务
echo "🔧 启动基础服务 (PostgreSQL, MinIO, Redis)..."
docker-compose -f docker-compose.dev.yml up -d

# 等待服务启动
echo "⏳ 等待服务启动..."
sleep 10

# 检查服务健康状态
echo "🔍 检查服务状态..."
python scripts/health_check.py

echo "✅ 开发环境启动完成！"
echo ""
echo "🌐 服务访问地址："
echo "  - PostgreSQL: localhost:5432"
echo "  - MinIO API: http://localhost:9000"
echo "  - MinIO Console: http://localhost:9001"
echo "  - Redis: localhost:6379"
echo ""
echo "📝 后续步骤："
echo "  1. 初始化数据库: python database/init_db.py"
echo "  2. 启动后端服务: cd backend && uvicorn app.main:app --reload"
echo "  3. 启动前端服务: cd frontend && npm start"