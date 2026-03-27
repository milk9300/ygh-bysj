"""
订单模块 URL 配置
校园快递代取平台 - 订单路由
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import OrderViewSet, AdminOrderListView, AdminOrderDetailView, AdminOrderTrendView

router = DefaultRouter()
router.register('', OrderViewSet, basename='order')

urlpatterns = [
    # 管理员订单管理接口（放在 router 之前，避免被 router 拦截）
    path('admin/orders/', AdminOrderListView.as_view(), name='admin-order-list'),
    path('admin/orders/<int:pk>/', AdminOrderDetailView.as_view(), name='admin-order-detail'),
    path('admin/trend/', AdminOrderTrendView.as_view(), name='admin-order-trend'),
    # 普通订单接口
    path('', include(router.urls)),
]
