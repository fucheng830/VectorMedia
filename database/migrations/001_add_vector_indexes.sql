-- Migration: Add vector indexes after data insertion
-- This migration should be run after inserting vector data

-- 创建向量索引（需要有数据后执行）
-- 余弦相似度索引
-- CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_vectors_cosine 
--     ON vectors USING ivfflat (vector vector_cosine_ops) WITH (lists = 100);

-- 欧几里得距离索引  
-- CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_vectors_l2 
--     ON vectors USING ivfflat (vector vector_l2_ops) WITH (lists = 100);

-- 内积索引
-- CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_vectors_inner_product 
--     ON vectors USING ivfflat (vector vector_ip_ops) WITH (lists = 100);

-- 注意：
-- 1. lists 参数应该设置为大约行数的平方根
-- 2. 索引创建需要至少 1000 行数据
-- 3. 使用 CONCURRENTLY 避免锁表
-- 4. 根据实际数据量调整 lists 参数