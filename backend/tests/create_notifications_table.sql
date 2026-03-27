-- 创建通知表
-- 如果表已存在则先删除（谨慎使用）
-- DROP TABLE IF EXISTS notifications;

-- 创建通知表
CREATE TABLE IF NOT EXISTS notifications (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id BIGINT NOT NULL,
    title VARCHAR(64) NOT NULL,
    content TEXT NOT NULL,
    notification_type VARCHAR(32) NOT NULL,
    order_id BIGINT NULL,
    is_read TINYINT(1) NOT NULL DEFAULT 0,
    created_at DATETIME(6) NOT NULL,
    read_at DATETIME(6) NULL,
    
    -- 外键约束
    CONSTRAINT fk_notifications_user 
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_notifications_order 
        FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
    
    -- 索引
    INDEX notificatio_user_id_a4dd5c_idx (user_id, is_read),
    INDEX notificatio_user_id_611c58_idx (user_id, created_at DESC)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 验证表创建
SELECT 'notifications 表创建成功' AS result;
DESCRIBE notifications;
