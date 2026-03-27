"""
用户模块 URL 配置
校园快递代取平台 - 用户模块路由
"""

from django.urls import path
from .views import (
    WeChatLoginView,
    AdminLoginView,
    UserProfileView,
    RunnerApplicationView,
    RunnerApplicationListView,
    RunnerApplicationReviewView,
    RunnerApplicationDetailView,
    AdminDashboardView,
    AdminUserListView,
    AdminUserDetailView,
    MockLoginView,
    ImageUploadView,
)

urlpatterns = [
    # 微信小程序登录
    path('wechat-login/', WeChatLoginView.as_view(), name='wechat-login'),
    # 模拟登录（本地开发测试用）
    path('mock-login/', MockLoginView.as_view(), name='mock-login'),
    # 管理员登录
    path('admin-login/', AdminLoginView.as_view(), name='admin-login'),
    # 用户信息
    path('profile/', UserProfileView.as_view(), name='user-profile'),
    # 图片上传
    path('upload-image/', ImageUploadView.as_view(), name='upload-image'),
    # 跑腿员申请（用户端）
    path('runner-apply/', RunnerApplicationView.as_view(), name='runner-apply'),
    # 跑腿员申请管理（管理员端）
    path('admin/runner-applications/', RunnerApplicationListView.as_view(), name='runner-application-list'),
    path('admin/runner-applications/<int:pk>/', RunnerApplicationDetailView.as_view(), name='runner-application-detail'),
    path('admin/runner-applications/<int:pk>/review/', RunnerApplicationReviewView.as_view(), name='runner-application-review'),
    # 管理员数据统计
    path('admin/dashboard/', AdminDashboardView.as_view(), name='admin-dashboard'),
    # 用户管理（管理员端）
    path('admin/users/', AdminUserListView.as_view(), name='admin-user-list'),
    path('admin/users/<int:pk>/', AdminUserDetailView.as_view(), name='admin-user-detail'),
]
