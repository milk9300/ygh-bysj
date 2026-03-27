# 校园快递代取平台 - 后端服务

## 技术栈

- Python 3.10+
- Django 4.2
- Django REST Framework
- MySQL 8.0
- JWT 认证

## 快速开始

### 1. 创建虚拟环境

```bash
python -m venv venv
venv\Scripts\activate  # Windows
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置数据库

在 MySQL 中创建数据库：

```sql
CREATE DATABASE campus_express CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

修改 `config/settings.py` 中的数据库配置（如需要）。

### 4. 执行数据库迁移

```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. 创建超级用户（可选）

```bash
python manage.py createsuperuser
```

### 6. 启动开发服务器

```bash
python manage.py runserver
```

服务将在 http://127.0.0.1:8000 启动。

## 项目结构

```
backend/
├── config/                 # 项目配置
│   ├── settings.py        # Django 设置
│   ├── urls.py            # 主路由
│   └── wsgi.py            # WSGI 配置
├── apps/
│   ├── users/             # 用户模块
│   ├── orders/            # 订单模块
│   ├── locations/         # 地点模块
│   ├── wallet/            # 钱包模块
│   ├── reviews/           # 评价模块
│   └── notifications/     # 通知模块
├── utils/                 # 工具函数
│   ├── wechat.py         # 微信登录
│   ├── permissions.py    # 权限控制
│   ├── pricing.py        # 价格计算
│   ├── response.py       # 响应格式
│   └── exceptions.py     # 异常处理
├── tests/                 # 测试目录
├── requirements.txt       # 依赖列表
└── manage.py
```

## 运行测试

```bash
pytest
```
