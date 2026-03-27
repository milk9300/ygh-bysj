"""
Pytest 配置文件
校园快递代取平台 - 测试配置
"""

import os
import django
from django.conf import settings

# 设置 Django 配置模块
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')


def pytest_configure():
    """
    pytest 配置钩子
    在测试运行前配置 Django
    """
    # 使用 SQLite 内存数据库进行测试
    settings.DATABASES['default'] = {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': ':memory:',
    }
    django.setup()
