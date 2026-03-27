"""
地点序列化器
校园快递代取平台 - 地点管理模块

定价规则已简化为按包裹类型统一定价：
- 小件: 1元
- 大件: 2元
- 紧急订单: 用户自定义价格（3-50元）
"""

from rest_framework import serializers
from .models import ExpressStation, Dormitory, PriceRule


class ExpressStationSerializer(serializers.ModelSerializer):
    """
    快递站点序列化器 - 用于列表和详情展示
    """
    class Meta:
        model = ExpressStation
        fields = ['id', 'name', 'address', 'is_active', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class ExpressStationListSerializer(serializers.ModelSerializer):
    """
    快递站点列表序列化器 - 用于用户选择（精简字段）
    """
    class Meta:
        model = ExpressStation
        fields = ['id', 'name', 'address']


class DormitorySerializer(serializers.ModelSerializer):
    """
    宿舍楼序列化器 - 用于列表和详情展示
    """
    class Meta:
        model = Dormitory
        fields = ['id', 'name', 'area', 'is_active', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class DormitoryListSerializer(serializers.ModelSerializer):
    """
    宿舍楼列表序列化器 - 用于用户选择（精简字段）
    """
    class Meta:
        model = Dormitory
        fields = ['id', 'name', 'area']


class PriceRuleSerializer(serializers.ModelSerializer):
    """
    价格规则序列化器（简化版，仅保留佣金比例配置）
    """
    class Meta:
        model = PriceRule
        fields = [
            'id', 'name', 'commission_rate', 
            'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']


class CalculatePriceSerializer(serializers.Serializer):
    """
    价格计算请求序列化器
    
    根据包裹类型计算价格：
    - small: 小件 1元
    - large: 大件 2元
    - urgent: 紧急订单 3-50元（用户自定义）
    """
    package_type = serializers.ChoiceField(
        choices=['small', 'large', 'urgent'],
        default='small',
        help_text='包裹类型: small=小件, large=大件, urgent=紧急订单'
    )
    custom_price = serializers.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        required=False,
        allow_null=True,
        help_text='紧急订单的自定义价格（3-50元）'
    )


class CalculatePriceResponseSerializer(serializers.Serializer):
    """
    价格计算响应序列化器
    """
    package_type = serializers.CharField(help_text='包裹类型')
    package_type_display = serializers.CharField(help_text='包裹类型显示名称')
    price = serializers.DecimalField(max_digits=10, decimal_places=2, help_text='配送费')
    commission = serializers.DecimalField(max_digits=10, decimal_places=2, help_text='跑腿员佣金')
