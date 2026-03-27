"""快速修复数据库字段"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.db import connection

with connection.cursor() as cursor:
    try:
        cursor.execute("""
            ALTER TABLE orders 
            ADD COLUMN package_type VARCHAR(16) NOT NULL DEFAULT 'small'
        """)
        print("✅ 字段添加成功")
    except Exception as e:
        print(f"错误: {e}")
