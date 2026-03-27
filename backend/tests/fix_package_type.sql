-- 修复 orders 表缺失的 package_type 字段
-- 该字段在迁移记录中标记为已应用，但实际未创建

USE campus_express_delivery;

-- 检查字段是否存在
SELECT COLUMN_NAME 
FROM INFORMATION_SCHEMA.COLUMNS 
WHERE TABLE_SCHEMA = 'campus_express_delivery' 
  AND TABLE_NAME = 'orders' 
  AND COLUMN_NAME = 'package_type';

-- 如果字段不存在，则添加
ALTER TABLE orders 
ADD COLUMN package_type VARCHAR(16) NOT NULL DEFAULT 'small' 
COMMENT '包裹类型: small=小件, large=大件, urgent=紧急订单'
AFTER address_detail;

-- 验证字段已添加
DESCRIBE orders;
