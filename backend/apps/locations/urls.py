"""
地点模块 URL 配置
校园快递代取平台 - 地点管理模块
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    ExpressStationViewSet, 
    DormitoryViewSet, 
    PriceRuleViewSet,
    calculate_price_view
)

router = DefaultRouter()
router.register(r'stations', ExpressStationViewSet, basename='station')
router.register(r'dormitories', DormitoryViewSet, basename='dormitory')
router.register(r'price-rules', PriceRuleViewSet, basename='price-rule')

urlpatterns = [
    path('', include(router.urls)),
    path('calculate-price/', calculate_price_view, name='calculate-price'),
]
