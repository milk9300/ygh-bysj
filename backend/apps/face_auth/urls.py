"""
人脸认证路由配置
"""

from django.urls import path
from . import views

urlpatterns = [
    # 人脸图片上传（公开，用于登录）
    path('upload/', views.FaceImageUploadView.as_view(), name='face-upload'),
    # 人脸注册（需登录）
    path('register/', views.FaceRegisterView.as_view(), name='face-register'),
    # 人脸登录（公开，异步）
    path('login/', views.FaceLoginView.as_view(), name='face-login'),
    # 查询人脸登录任务状态（公开）
    path('login/status/<uuid:task_id>/', views.FaceLoginTaskStatusView.as_view(), name='face-login-status'),
    # 查询绑定状态（需登录）
    path('status/', views.FaceStatusView.as_view(), name='face-status'),
    # 删除人脸绑定（需登录）
    path('delete/', views.FaceDeleteView.as_view(), name='face-delete'),
    
    # 管理员接口
    path('admin/stats/', views.AdminFaceStatsView.as_view(), name='admin-face-stats'),
    path('admin/users/<int:user_id>/face/', views.AdminUserFaceView.as_view(), name='admin-user-face'),
]
