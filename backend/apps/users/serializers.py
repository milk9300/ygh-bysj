"""
用户序列化器
校园快递代取平台 - 用户模块序列化器
"""

from rest_framework import serializers
from .models import User


class UserSerializer(serializers.ModelSerializer):
    """
    用户基础序列化器
    用于用户信息的展示
    """
    dormitory_name = serializers.CharField(source='dormitory.name', read_only=True, default='')
    role_display = serializers.CharField(source='get_role_display', read_only=True)
    is_profile_complete = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = User
        fields = [
            'id', 'openid', 'nickname', 'avatar', 'phone', 
            'real_name', 'student_id', 'role', 'role_display',
            'dormitory', 'dormitory_name', 'room_number',
            'is_profile_complete', 'created_at'
        ]
        read_only_fields = ['id', 'openid', 'role', 'created_at']


class UserProfileUpdateSerializer(serializers.ModelSerializer):
    """
    用户信息更新序列化器
    用于更新手机号、宿舍等信息
    """
    class Meta:
        model = User
        fields = ['nickname', 'avatar', 'phone', 'dormitory', 'room_number']
    
    def validate_phone(self, value):
        """验证手机号格式"""
        if value and len(value) != 11:
            raise serializers.ValidationError('手机号必须为11位')
        if value and not value.isdigit():
            raise serializers.ValidationError('手机号必须为纯数字')
        return value


class WeChatLoginSerializer(serializers.Serializer):
    """
    微信登录序列化器
    """
    code = serializers.CharField(required=True, help_text='微信登录code')
    nickname = serializers.CharField(required=False, allow_blank=True, default='')
    avatar = serializers.CharField(required=False, allow_blank=True, default='')


class AdminLoginSerializer(serializers.Serializer):
    """
    管理员登录序列化器
    """
    username = serializers.CharField(required=True, help_text='用户名')
    password = serializers.CharField(required=True, write_only=True, help_text='密码')


class UserSimpleSerializer(serializers.ModelSerializer):
    """
    用户简要信息序列化器
    用于订单列表等场景展示用户基本信息
    """
    class Meta:
        model = User
        fields = ['id', 'nickname', 'avatar', 'phone']


class UserBriefSerializer(serializers.ModelSerializer):
    """
    用户简要信息序列化器（含宿舍信息）
    用于订单详情等场景展示用户信息
    """
    dormitory_name = serializers.CharField(source='dormitory.name', read_only=True, default='')
    
    class Meta:
        model = User
        fields = ['id', 'nickname', 'avatar', 'phone', 'dormitory_name', 'room_number']


class RunnerSerializer(serializers.ModelSerializer):
    """
    跑腿员信息序列化器
    用于展示跑腿员信息（含评分等）
    """
    dormitory_name = serializers.CharField(source='dormitory.name', read_only=True, default='')
    average_rating = serializers.SerializerMethodField()
    completed_orders = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = [
            'id', 'nickname', 'avatar', 'phone', 
            'dormitory_name', 'average_rating', 'completed_orders'
        ]
    
    def get_average_rating(self, obj):
        """获取跑腿员平均评分"""
        from apps.reviews.models import Review
        reviews = Review.objects.filter(runner=obj)
        if not reviews.exists():
            return None
        total = sum(r.rating for r in reviews)
        return round(total / reviews.count(), 1)
    
    def get_completed_orders(self, obj):
        """获取已完成订单数"""
        from apps.orders.models import Order
        return Order.objects.filter(runner=obj, status=4).count()



class RunnerApplicationCreateSerializer(serializers.ModelSerializer):
    """
    跑腿员申请创建序列化器
    用于提交跑腿员申请
    """
    class Meta:
        model = None  # 将在下面设置
        fields = ['real_name', 'student_id', 'phone', 'id_card_image']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from .models import RunnerApplication
        self.Meta.model = RunnerApplication
    
    def validate_phone(self, value):
        """验证手机号格式"""
        if len(value) != 11:
            raise serializers.ValidationError('手机号必须为11位')
        if not value.isdigit():
            raise serializers.ValidationError('手机号必须为纯数字')
        return value
    
    def validate_student_id(self, value):
        """验证学号"""
        if not value:
            raise serializers.ValidationError('学号不能为空')
        return value
    
    def validate_real_name(self, value):
        """验证真实姓名"""
        if not value or len(value) < 2:
            raise serializers.ValidationError('请输入有效的真实姓名')
        return value
    
    def validate(self, attrs):
        """检查用户是否已有待审核或已通过的申请"""
        user = self.context['request'].user
        from .models import RunnerApplication
        
        # 检查是否已经是跑腿员
        if user.role >= 1:
            raise serializers.ValidationError('您已经是跑腿员，无需重复申请')
        
        # 检查是否有待审核的申请
        existing = RunnerApplication.objects.filter(
            user=user, 
            status=0
        ).exists()
        if existing:
            raise serializers.ValidationError('您已有待审核的申请，请等待审核结果')
        
        return attrs
    
    def create(self, validated_data):
        from .models import RunnerApplication
        validated_data['user'] = self.context['request'].user
        return RunnerApplication.objects.create(**validated_data)


class RunnerApplicationSerializer(serializers.ModelSerializer):
    """
    跑腿员申请详情序列化器
    用于展示申请信息
    """
    user_nickname = serializers.CharField(source='user.nickname', read_only=True)
    user_avatar = serializers.CharField(source='user.avatar', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    reviewed_by_name = serializers.CharField(source='reviewed_by.nickname', read_only=True, default='')
    id_card_image_url = serializers.SerializerMethodField()
    
    class Meta:
        model = None  # 将在下面设置
        fields = [
            'id', 'user', 'user_nickname', 'user_avatar',
            'real_name', 'student_id', 'phone', 'id_card_image', 'id_card_image_url',
            'status', 'status_display', 'reject_reason',
            'created_at', 'reviewed_at', 'reviewed_by', 'reviewed_by_name'
        ]
        read_only_fields = [
            'id', 'user', 'status', 'reject_reason', 
            'created_at', 'reviewed_at', 'reviewed_by'
        ]
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from .models import RunnerApplication
        self.Meta.model = RunnerApplication
    
    def get_id_card_image_url(self, obj):
        """
        获取学生证照片的完整 URL
        处理相对路径和旧的临时路径
        """
        if not obj.id_card_image:
            return ''
        
        # 如果已经是完整 URL（http 开头），直接返回
        if obj.id_card_image.startswith('http'):
            return obj.id_card_image
        
        # 如果是相对路径，拼接完整 URL
        request = self.context.get('request')
        if request:
            # 使用请求的 scheme 和 host 构建完整 URL
            return request.build_absolute_uri('/' + obj.id_card_image.lstrip('/'))
        
        # 没有 request 上下文时，返回相对路径
        return '/' + obj.id_card_image.lstrip('/')


class RunnerApplicationReviewSerializer(serializers.Serializer):
    """
    跑腿员申请审核序列化器
    用于管理员审核申请
    """
    action = serializers.ChoiceField(
        choices=['approve', 'reject'],
        help_text='审核操作：approve=通过，reject=拒绝'
    )
    reject_reason = serializers.CharField(
        required=False, 
        allow_blank=True, 
        default='',
        help_text='拒绝原因（拒绝时必填）'
    )
    
    def validate(self, attrs):
        action = attrs.get('action')
        reject_reason = attrs.get('reject_reason', '')
        
        if action == 'reject' and not reject_reason:
            raise serializers.ValidationError({'reject_reason': '拒绝时必须填写拒绝原因'})
        
        return attrs


class UserAdminListSerializer(serializers.ModelSerializer):
    """
    用户管理列表序列化器（管理员）
    用于管理员查看用户列表
    """
    dormitory_name = serializers.CharField(source='dormitory.name', read_only=True, default='')
    role_display = serializers.CharField(source='get_role_display', read_only=True)
    is_profile_complete = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = User
        fields = [
            'id', 'openid', 'username', 'nickname', 'avatar', 'phone',
            'real_name', 'student_id', 'role', 'role_display',
            'dormitory', 'dormitory_name', 'room_number',
            'is_profile_complete', 'is_active', 'created_at'
        ]


class UserAdminDetailSerializer(serializers.ModelSerializer):
    """
    用户管理详情序列化器（管理员）
    用于管理员查看用户详情
    """
    dormitory_name = serializers.CharField(source='dormitory.name', read_only=True, default='')
    role_display = serializers.CharField(source='get_role_display', read_only=True)
    is_profile_complete = serializers.BooleanField(read_only=True)
    order_count = serializers.SerializerMethodField()
    delivery_count = serializers.SerializerMethodField()
    wallet_balance = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = [
            'id', 'openid', 'username', 'nickname', 'avatar', 'phone',
            'real_name', 'student_id', 'role', 'role_display',
            'dormitory', 'dormitory_name', 'room_number',
            'is_profile_complete', 'is_active', 'created_at', 'updated_at',
            'order_count', 'delivery_count', 'wallet_balance'
        ]
    
    def get_order_count(self, obj):
        """获取用户发布的订单数量"""
        return obj.orders.count()
    
    def get_delivery_count(self, obj):
        """获取用户配送的订单数量（跑腿员）"""
        return obj.deliveries.count()
    
    def get_wallet_balance(self, obj):
        """获取用户钱包余额"""
        try:
            return str(obj.wallet.balance)
        except Exception:
            return '0.00'
