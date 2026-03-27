"""
订单序列化器
校园快递代取平台 - 订单模块序列化器
"""

from rest_framework import serializers
from decimal import Decimal

from .models import Order
from apps.locations.models import ExpressStation, Dormitory
from apps.users.serializers import UserBriefSerializer
from apps.locations.serializers import ExpressStationSerializer, DormitorySerializer
from utils.pricing import (
    get_price_by_package_type, 
    calculate_commission,
    PACKAGE_SMALL,
    PACKAGE_LARGE,
    PACKAGE_URGENT,
)


class OrderCreateSerializer(serializers.ModelSerializer):
    """
    订单创建序列化器
    
    用于验证和创建新订单，根据包裹类型计算价格。
    
    定价规则：
    - 小件(small): 1元
    - 大件(large): 2元
    - 紧急订单(urgent): 用户自定义价格（3-50元）
    """
    station_id = serializers.IntegerField(write_only=True)
    dormitory_id = serializers.IntegerField(write_only=True)
    package_type = serializers.ChoiceField(
        choices=Order.PACKAGE_TYPE_CHOICES,
        default=PACKAGE_SMALL
    )
    custom_price = serializers.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        required=False,
        allow_null=True,
        help_text='紧急订单的自定义价格（3-50元）'
    )
    
    class Meta:
        model = Order
        fields = [
            'station_id',
            'dormitory_id', 
            'pickup_code',
            'receiver_name',
            'address_detail',
            'remark',
            'package_type',
            'custom_price',
        ]
    
    def validate_station_id(self, value):
        """验证快递站点是否存在且启用"""
        try:
            station = ExpressStation.objects.get(id=value, is_active=True)
        except ExpressStation.DoesNotExist:
            raise serializers.ValidationError('快递站点不存在或已停用')
        return value
    
    def validate_dormitory_id(self, value):
        """验证宿舍楼是否存在且启用"""
        try:
            dormitory = Dormitory.objects.get(id=value, is_active=True)
        except Dormitory.DoesNotExist:
            raise serializers.ValidationError('宿舍楼不存在或已停用')
        return value
    
    def validate_pickup_code(self, value):
        """验证取件码不为空"""
        if not value or not value.strip():
            raise serializers.ValidationError('取件码不能为空')
        return value.strip()
    
    def validate_receiver_name(self, value):
        """验证收件人姓名不为空"""
        if not value or not value.strip():
            raise serializers.ValidationError('收件人姓名不能为空')
        return value.strip()
    
    def validate_address_detail(self, value):
        """验证详细地址不为空"""
        if not value or not value.strip():
            raise serializers.ValidationError('详细地址不能为空')
        return value.strip()
    
    def validate(self, attrs):
        """
        整体验证，根据包裹类型计算价格和佣金
        """
        station_id = attrs['station_id']
        dormitory_id = attrs['dormitory_id']
        package_type = attrs.get('package_type', PACKAGE_SMALL)
        custom_price = attrs.get('custom_price')
        
        # 获取站点和宿舍楼
        station = ExpressStation.objects.get(id=station_id)
        dormitory = Dormitory.objects.get(id=dormitory_id)
        
        # 根据包裹类型计算价格
        try:
            price = get_price_by_package_type(package_type, custom_price)
        except ValueError as e:
            raise serializers.ValidationError(str(e))
        
        # 计算佣金（80%）
        commission = calculate_commission(price)
        
        # 存储计算结果
        attrs['station'] = station
        attrs['dormitory'] = dormitory
        attrs['price'] = price
        attrs['commission'] = commission
        
        return attrs
    
    def create(self, validated_data):
        """创建订单"""
        # 移除临时字段
        validated_data.pop('station_id', None)
        validated_data.pop('dormitory_id', None)
        validated_data.pop('custom_price', None)
        
        # 设置用户
        validated_data['user'] = self.context['request'].user
        
        return Order.objects.create(**validated_data)


class OrderListSerializer(serializers.ModelSerializer):
    """
    订单列表序列化器
    
    用于订单列表展示，包含基本信息和关联对象的简要信息。
    """
    station_name = serializers.CharField(source='station.name', read_only=True)
    dormitory_name = serializers.CharField(source='dormitory.name', read_only=True)
    dormitory_area = serializers.CharField(source='dormitory.area', read_only=True)
    status_display = serializers.CharField(read_only=True)
    package_type_display = serializers.CharField(source='get_package_type_display', read_only=True)
    runner_nickname = serializers.SerializerMethodField()
    user_phone = serializers.CharField(source='user.phone', read_only=True, default='')
    user_nickname = serializers.CharField(source='user.nickname', read_only=True, default='')
    
    class Meta:
        model = Order
        fields = [
            'id',
            'station_name',
            'dormitory_name',
            'dormitory_area',
            'pickup_code',
            'receiver_name',
            'address_detail',
            'remark',
            'package_type',
            'package_type_display',
            'price',
            'commission',
            'status',
            'status_display',
            'runner_nickname',
            'user_phone',
            'user_nickname',
            'created_at',
            'accepted_at',
            'delivered_at',
        ]
    
    def get_runner_nickname(self, obj):
        """获取跑腿员昵称"""
        if obj.runner:
            return obj.runner.nickname or f'跑腿员{obj.runner.id}'
        return None


class OrderDetailSerializer(serializers.ModelSerializer):
    """
    订单详情序列化器
    
    用于订单详情展示，包含完整信息和关联对象的详细信息。
    """
    station = ExpressStationSerializer(read_only=True)
    dormitory = DormitorySerializer(read_only=True)
    user = UserBriefSerializer(read_only=True)
    runner = UserBriefSerializer(read_only=True)
    status_display = serializers.CharField(read_only=True)
    package_type_display = serializers.CharField(source='get_package_type_display', read_only=True)
    can_cancel = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = Order
        fields = [
            'id',
            'user',
            'runner',
            'station',
            'dormitory',
            'pickup_code',
            'receiver_name',
            'address_detail',
            'remark',
            'package_type',
            'package_type_display',
            'price',
            'commission',
            'status',
            'status_display',
            'can_cancel',
            'created_at',
            'updated_at',
            'accepted_at',
            'picked_at',
            'delivered_at',
            'completed_at',
            'cancelled_at',
        ]


class OrderHallSerializer(serializers.ModelSerializer):
    """
    订单大厅序列化器
    
    用于跑腿员查看待接单订单，显示必要的接单信息。
    """
    station_name = serializers.CharField(source='station.name', read_only=True)
    station_address = serializers.CharField(source='station.address', read_only=True)
    dormitory_name = serializers.CharField(source='dormitory.name', read_only=True)
    dormitory_area = serializers.CharField(source='dormitory.area', read_only=True)
    package_type_display = serializers.CharField(source='get_package_type_display', read_only=True)
    
    class Meta:
        model = Order
        fields = [
            'id',
            'station_name',
            'station_address',
            'dormitory_name',
            'dormitory_area',
            'address_detail',
            'package_type',
            'package_type_display',
            'commission',
            'created_at',
        ]


class OrderAdminListSerializer(serializers.ModelSerializer):
    """
    订单管理列表序列化器（管理员）
    
    用于管理员查看订单列表，包含用户和跑腿员信息。
    """
    station_name = serializers.CharField(source='station.name', read_only=True)
    dormitory_name = serializers.CharField(source='dormitory.name', read_only=True)
    status_display = serializers.CharField(read_only=True)
    package_type_display = serializers.CharField(source='get_package_type_display', read_only=True)
    user_nickname = serializers.CharField(source='user.nickname', read_only=True, default='')
    user_phone = serializers.CharField(source='user.phone', read_only=True, default='')
    runner_nickname = serializers.SerializerMethodField()
    runner_phone = serializers.SerializerMethodField()
    
    class Meta:
        model = Order
        fields = [
            'id',
            'user',
            'user_nickname',
            'user_phone',
            'runner',
            'runner_nickname',
            'runner_phone',
            'station_name',
            'dormitory_name',
            'pickup_code',
            'receiver_name',
            'address_detail',
            'package_type',
            'package_type_display',
            'price',
            'commission',
            'status',
            'status_display',
            'created_at',
            'accepted_at',
            'completed_at',
            'cancelled_at',
        ]
    
    def get_runner_nickname(self, obj):
        """获取跑腿员昵称"""
        if obj.runner:
            return obj.runner.nickname or f'跑腿员{obj.runner.id}'
        return None
    
    def get_runner_phone(self, obj):
        """获取跑腿员手机号"""
        if obj.runner:
            return obj.runner.phone
        return None


class OrderAdminDetailSerializer(serializers.ModelSerializer):
    """
    订单管理详情序列化器（管理员）
    
    用于管理员查看订单详情，包含完整信息。
    """
    station = ExpressStationSerializer(read_only=True)
    dormitory = DormitorySerializer(read_only=True)
    user = UserBriefSerializer(read_only=True)
    runner = UserBriefSerializer(read_only=True)
    status_display = serializers.CharField(read_only=True)
    package_type_display = serializers.CharField(source='get_package_type_display', read_only=True)
    
    class Meta:
        model = Order
        fields = [
            'id',
            'user',
            'runner',
            'station',
            'dormitory',
            'pickup_code',
            'receiver_name',
            'address_detail',
            'remark',
            'package_type',
            'package_type_display',
            'price',
            'commission',
            'status',
            'status_display',
            'created_at',
            'updated_at',
            'accepted_at',
            'picked_at',
            'delivered_at',
            'completed_at',
            'cancelled_at',
        ]
