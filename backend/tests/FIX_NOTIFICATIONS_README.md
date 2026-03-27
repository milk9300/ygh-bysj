# 修复通知表问题

## 问题描述
访问 `/api/notifications/unread-count/` 接口时报 500 错误，提示数据库错误 (ProgrammingError)。

## 原因分析
通知表 `notifications` 可能不存在或结构不完整。

## 解决方案

### 方案 1: 使用 Django 迁移（推荐）

在 `backend` 目录下执行:

```bash
# 激活虚拟环境
venv\Scripts\activate

# 执行迁移
python manage.py migrate notifications

# 验证
python manage.py showmigrations notifications
```

### 方案 2: 手动执行 SQL

如果迁移失败，可以手动在 MySQL 中执行 SQL:

1. 打开 MySQL 客户端或 Navicat
2. 选择你的数据库
3. 执行 `backend/tests/create_notifications_table.sql` 文件中的 SQL 语句

### 方案 3: 检查并修复

运行检查脚本:

```bash
cd backend
venv\Scripts\activate
python tests\check_notifications_table.py
```

## 验证修复

修复后，访问以下接口验证:

```
GET http://localhost:8000/api/notifications/unread-count/
```

应该返回:
```json
{
  "code": 0,
  "data": {
    "unread_count": 0
  },
  "message": "success"
}
```

## 注意事项

1. 确保 MySQL 服务正在运行
2. 确保数据库连接配置正确 (`backend/config/settings.py`)
3. 如果表已存在但结构不对，需要先备份数据再删除重建
