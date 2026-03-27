"""
修复数据库字段缺失问题
手动添加 package_type 字段到 orders 表
"""

import os
import sys
import django

# 设置 Django 环境
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.db import connection


def fix_package_type_field():
    """添加 package_type 字段到 orders 表"""
    print("=" * 60)
    print("修复 orders 表的 package_type 字段")
    print("=" * 60)
    
    with connection.cursor() as cursor:
        # 1. 检查字段是否存在
        print("\n1. 检查字段是否存在...")
        cursor.execute("""
            SELECT COLUMN_NAME 
            FROM INFORMATION_SCHEMA.COLUMNS 
            WHERE TABLE_SCHEMA = DATABASE()
              AND TABLE_NAME = 'orders' 
              AND COLUMN_NAME = 'package_type'
        """)
        result = cursor.fetchone()
        
        if result:
            print("✅ package_type 字段已存在")
            return
        
        print("❌ package_type 字段不存在，开始添加...")
        
        # 2. 添加字段
        print("\n2. 添加 package_type 字段...")
        try:
            cursor.execute("""
                ALTER TABLE orders 
                ADD COLUMN package_type VARCHAR(16) NOT NULL DEFAULT 'small' 
                COMMENT '包裹类型: small=小件, large=大件, urgent=紧急订单'
                AFTER address_detail
            """)
            print("✅ 字段添加成功")
        except Exception as e:
            print(f"❌ 添加字段失败: {e}")
            return
        
        # 3. 验证字段
        print("\n3. 验证字段...")
        cursor.execute("DESCRIBE orders")
        columns = cursor.fetchall()
        
        package_type_found = False
        for col in columns:
            if col[0] == 'package_type':
                package_type_found = True
                print(f"✅ 字段验证成功:")
                print(f"   - 字段名: {col[0]}")
                print(f"   - 类型: {col[1]}")
                print(f"   - 允许NULL: {col[2]}")
                print(f"   - 默认值: {col[4]}")
                break
        
        if not package_type_found:
            print("❌ 字段验证失败")
    
    print("\n" + "=" * 60)
    print("修复完成")
    print("=" * 60)


if __name__ == '__main__':
    fix_package_type_field()
