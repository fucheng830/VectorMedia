# 依赖服务健康检查脚本

import time
import sys
import psycopg2
import redis
from minio import Minio
from minio.error import S3Error

def check_postgres(host='localhost', port=5432, user='postgres', password='postgres123', database='vectormedia'):
    """检查PostgreSQL连接"""
    try:
        conn = psycopg2.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=database
        )
        cursor = conn.cursor()
        cursor.execute("SELECT 1")
        cursor.close()
        conn.close()
        print("✅ PostgreSQL连接正常")
        return True
    except Exception as e:
        print(f"❌ PostgreSQL连接失败: {e}")
        return False

def check_redis(host='localhost', port=6379, password='redis123'):
    """检查Redis连接"""
    try:
        r = redis.Redis(host=host, port=port, password=password, decode_responses=True)
        r.ping()
        print("✅ Redis连接正常")
        return True
    except Exception as e:
        print(f"❌ Redis连接失败: {e}")
        return False

def check_minio(endpoint='localhost:9000', access_key='minioadmin', secret_key='minioadmin123'):
    """检查MinIO连接"""
    try:
        client = Minio(
            endpoint,
            access_key=access_key,
            secret_key=secret_key,
            secure=False
        )
        # 检查服务是否可用
        buckets = client.list_buckets()
        print("✅ MinIO连接正常")
        return True
    except Exception as e:
        print(f"❌ MinIO连接失败: {e}")
        return False

def main():
    """主检查函数"""
    print("🔍 正在检查服务状态...")
    
    services = {
        'PostgreSQL': check_postgres,
        'Redis': check_redis,
        'MinIO': check_minio
    }
    
    failed_services = []
    
    for service_name, check_func in services.items():
        print(f"\n检查 {service_name}...")
        if not check_func():
            failed_services.append(service_name)
        time.sleep(1)
    
    if failed_services:
        print(f"\n❌ 以下服务未就绪: {', '.join(failed_services)}")
        print("请确保运行: docker-compose up -d")
        sys.exit(1)
    else:
        print("\n🎉 所有服务已就绪！")
        sys.exit(0)

if __name__ == "__main__":
    main()