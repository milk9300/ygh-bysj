"""
通知模块 URL 配置
校园快递代取平台 - 通知模块
"""

from django.urls import path
from .views import (
    NotificationListView,
    NotificationDetailView,
    NotificationMarkReadView,
    NotificationUnreadCountView,
)

urlpatterns = [
    # 通知列表
    path('', NotificationListView.as_view(), name='notification-list'),
    
    # 未读数量
    path('unread-count/', NotificationUnreadCountView.as_view(), name='notification-unread-count'),
    
    # 标记已读
    path('mark-read/', NotificationMarkReadView.as_view(), name='notification-mark-read'),
    
    # 通知详情
    path('<int:pk>/', NotificationDetailView.as_view(), name='notification-detail'),
]
