"""
检查并修复通知表
"""
import os
import sys
import django

# 设置 Django 环境
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.db import connection

def check_and_fix_notifications_table():
    """检查并修复通知表"""
    cursor = connection.cursor()
    
    # 1. 检查表是否存在
    cursor.execute("""
        SELECT COUNT(*)
        FROM information_schema.tables 
        WHERE table_schema = DATABASE() 
        AND table_name = 'notifications'
    """)
    table_exists = cursor.fetchone()[0] > 0
    
    print(f"通知表是否存在: {table_exists}")
    
    if not table_exists:
        print("\n❌ 通知表不存在，需要创建")
        print("\n请执行以下步骤:")
        print("1. 在 backend 目录下运行: python manage.py migrate notifications")
        print("2. 或者手动执行 SQL 创建表")
        return False
    
    # 2. 检查表结构
    cursor.execute("DESCRIBE notifications")
    columns = {row[0]: row[1] for row in cursor.fetchall()}
    
    print("\n当前表字段:")
    for col_name, col_type in columns.items():
        print(f"  - {col_name}: {col_type}")
    
    # 3. 检查必需字段
    required_fields = {
        'id': 'bigint',
        'user_id': 'bigint',
        'title': 'varchar',
        'content': 'text',
        'notification_type': 'varchar',
        'is_read': 'tinyint',
        'created_at': 'datetime',
        'read_at': 'datetime',
        'order_id': 'bigint'
    }
    
    missing_fields = []
    for field, expected_type in required_fields.items():
        if field not in columns:
            missing_fields.append(field)
        elif expected_type not in columns[field].lower():
            print(f"⚠️  字段 {field} 类型不匹配: 期望包含 {expected_type}, 实际 {columns[field]}")
    
    if missing_fields:
        print(f"\n❌ 缺少字段: {', '.join(missing_fields)}")
        return False
    
    print("\n✅ 通知表结构正常")
    
    # 4. 检查数据
    cursor.execute("SELECT COUNT(*) FROM notifications")
    count = cursor.fetchone()[0]
    print(f"\n通知表记录数: {count}")
    
    return True

if __name__ == '__main__':
    try:
        result = check_and_fix_notifications_table()
        if result:
            print("\n✅ 通知表检查完成，一切正常")
        else:
            print("\n❌ 通知表存在问题，请按提示修复")
    except Exception as e:
        print(f"\n❌ 检查失败: {e}")
        import traceback
        traceback.print_exc()
