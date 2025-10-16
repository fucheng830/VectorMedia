#!/usr/bin/env python3
"""
VectorMedia 开发环境启动脚本 (Python版本)
解决Windows下端口冲突和编码问题
"""

import os
import sys
import subprocess
import time
import socket
import shutil
from pathlib import Path

def check_port(port, host='localhost'):
    """检查端口是否被占用"""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try:
            s.bind((host, port))
            return False  # 端口未被占用
        except OSError:
            return True   # 端口已被占用

def find_free_port(start_port, max_attempts=10):
    """寻找空闲端口"""
    for i in range(max_attempts):
        port = start_port + i
        if not check_port(port):
            return port
    raise RuntimeError(f"无法找到从 {start_port} 开始的空闲端口")

def run_command(cmd, shell=True, capture_output=False):
    """运行命令"""
    try:
        if capture_output:
            result = subprocess.run(cmd, shell=shell, capture_output=True, text=True)
            return result.returncode, result.stdout, result.stderr
        else:
            result = subprocess.run(cmd, shell=shell)
            return result.returncode, "", ""
    except Exception as e:
        print(f"[ERROR] 命令执行失败: {e}")
        return 1, "", str(e)

def main():
    print("[INFO] VectorMedia 开发环境启动脚本")
    print("=" * 50)
    
    # 获取项目根目录
    project_root = Path(__file__).parent.parent
    os.chdir(project_root)
    
    # 停止现有容器
    print("[INFO] 停止现有容器...")
    run_command("docker-compose -f docker-compose.dev.yml down", capture_output=True)
    
    # 寻找空闲端口
    print("[INFO] 检查端口可用性...")
    try:
        postgres_port = find_free_port(5433)
        minio_port = find_free_port(9002)
        redis_port = find_free_port(6380)
        
        print(f"[INFO] 使用端口: PostgreSQL={postgres_port}, MinIO={minio_port}, Redis={redis_port}")
    except RuntimeError as e:
        print(f"[ERROR] {e}")
        return 1
    
    # 设置环境变量
    os.environ['POSTGRES_PORT'] = str(postgres_port)
    os.environ['MINIO_PORT'] = str(minio_port)
    os.environ['REDIS_PORT'] = str(redis_port)
    os.environ['MINIO_CONSOLE_PORT'] = '9001'
    
    # 复制环境配置文件
    if not os.path.exists('.env'):
        print("[INFO] 复制环境配置文件...")
        if os.path.exists('.env.example'):
            shutil.copy('.env.example', '.env')
        else:
            print("[WARNING] .env.example 文件不存在")
    
    # 创建必要目录
    directories = ['database/migrations', 'deployment/nginx', 'logs']
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
    
    # 启动服务
    print("[INFO] 启动 Docker 服务...")
    returncode, stdout, stderr = run_command("docker-compose -f docker-compose.dev.yml up -d")
    
    if returncode != 0:
        print(f"[ERROR] Docker 启动失败: {stderr}")
        return 1
    
    # 等待服务启动
    print("[INFO] 等待服务启动...")
    time.sleep(15)
    
    # 检查容器状态
    print("[INFO] 检查容器状态...")
    returncode, stdout, stderr = run_command("docker-compose -f docker-compose.dev.yml ps", capture_output=True)
    print(stdout)
    
    # 显示成功信息
    print("\n" + "=" * 50)
    print("[SUCCESS] 开发环境启动完成！")
    print("\n[INFO] 服务访问地址：")
    print(f"  - PostgreSQL: localhost:{postgres_port}")
    print(f"  - MinIO API: http://localhost:{minio_port}")
    print(f"  - MinIO Console: http://localhost:9001")
    print(f"  - Redis: localhost:{redis_port}")
    
    print("\n[INFO] 默认账户信息：")
    print("  - MinIO: minioadmin / minioadmin123")
    print("  - PostgreSQL: postgres / postgres123")
    print("  - Redis: password=redis123")
    
    print("\n[INFO] 下一步操作：")
    print("  1. 初始化数据库: python database/init_db.py")
    print("  2. 启动后端服务: cd backend && pip install -r requirements.txt && uvicorn app.main:app --reload")
    print("  3. 启动前端服务: cd frontend && npm install && npm start")
    
    print(f"\n[TIP] 请修改 .env 文件中的数据库连接字符串为:")
    print(f"      DATABASE_URL=postgresql://postgres:postgres123@localhost:{postgres_port}/vectormedia_dev")
    
    return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n[INFO] 用户中断操作")
        sys.exit(0)
    except Exception as e:
        print(f"\n[ERROR] 启动失败: {e}")
        sys.exit(1)