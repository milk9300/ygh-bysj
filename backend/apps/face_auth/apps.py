"""
人脸认证应用配置
"""

from django.apps import AppConfig


class FaceAuthConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.face_auth'
    verbose_name = '人脸认证'
