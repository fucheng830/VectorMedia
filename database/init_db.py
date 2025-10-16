#!/usr/bin/env python3
"""
数据库初始化脚本
"""

import asyncio
import asyncpg
from loguru import logger
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.config import settings


async def init_database():
    """初始化数据库"""
    try:
        # 解析数据库URL
        db_url = settings.DATABASE_URL
        
        # 连接数据库
        logger.info("连接数据库...")
        conn = await asyncpg.connect(db_url)
        
        # 读取初始化脚本
        init_sql_path = os.path.join(os.path.dirname(__file__), "init.sql")
        
        if not os.path.exists(init_sql_path):
            logger.error(f"初始化脚本不存在: {init_sql_path}")
            return False
        
        with open(init_sql_path, 'r', encoding='utf-8') as f:
            init_sql = f.read()
        
        # 执行初始化脚本
        logger.info("执行数据库初始化脚本...")
        await conn.execute(init_sql)
        
        # 关闭连接
        await conn.close()
        
        logger.success("✅ 数据库初始化完成")
        return True
        
    except Exception as e:
        logger.error(f"❌ 数据库初始化失败: {e}")
        return False


async def check_database_connection():
    """检查数据库连接"""
    try:
        conn = await asyncpg.connect(settings.DATABASE_URL)
        
        # 检查pgvector扩展
        result = await conn.fetchval(
            "SELECT EXISTS(SELECT 1 FROM pg_extension WHERE extname = 'vector')"
        )
        
        if result:
            logger.success("✅ pgvector 扩展已安装")
        else:
            logger.warning("⚠️ pgvector 扩展未安装")
        
        # 检查表是否存在
        tables = await conn.fetch("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
            ORDER BY table_name
        """)
        
        if tables:
            logger.info("📋 数据库表:")
            for table in tables:
                logger.info(f"  - {table['table_name']}")
        else:
            logger.warning("⚠️ 数据库中没有表")
        
        await conn.close()
        return True
        
    except Exception as e:
        logger.error(f"❌ 数据库连接失败: {e}")
        return False


async def main():
    """主函数"""
    logger.info("🚀 开始数据库初始化...")
    
    # 检查连接
    if not await check_database_connection():
        logger.error("数据库连接失败，请检查配置")
        sys.exit(1)
    
    # 初始化数据库
    if await init_database():
        logger.success("🎉 数据库初始化成功!")
    else:
        logger.error("数据库初始化失败")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())