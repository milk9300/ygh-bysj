"""
评价序列化器
校园快递代取平台 - 评价模块
"""

from rest_framework import serializers
from .models import Review
from apps.orders.models import Order


class ReviewCreateSerializer(serializers.ModelSerializer):
    """
    创建评价序列化器
    
    用于用户提交订单评价，验证评分范围和订单状态。
    """
    order_id = serializers.IntegerField(write_only=True)
    
    class Meta:
        model = Review
        fields = ['order_id', 'rating', 'content']
    
    def validate_rating(self, value):
        """验证评分范围"""
        if not isinstance(value, int) or value < 1 or value > 5:
            raise serializers.ValidationError('评分必须是1-5的整数')
        return value
    
    def validate_order_id(self, value):
        """验证订单是否存在且可评价"""
        try:
            order = Order.objects.get(id=value)
        except Order.DoesNotExist:
            raise serializers.ValidationError('订单不存在')
        
        # 检查订单是否属于当前用户
        request = self.context.get('request')
        if request and order.user_id != request.user.id:
            raise serializers.ValidationError('无权评价此订单')
        
        # 检查订单状态是否为已完成
        if order.status != Order.STATUS_COMPLETED:
            raise serializers.ValidationError('只能评价已完成的订单')
        
        # 检查订单是否已有评价
        if hasattr(order, 'review'):
            raise serializers.ValidationError('该订单已评价')
        
        # 检查订单是否有跑腿员
        if not order.runner_id:
            raise serializers.ValidationError('该订单没有跑腿员，无法评价')
        
        return value
    
    def create(self, validated_data):
        """创建评价"""
        order_id = validated_data.pop('order_id')
        order = Order.objects.get(id=order_id)
        
        # 设置关联字段
        validated_data['order'] = order
        validated_data['user'] = self.context['request'].user
        validated_data['runner'] = order.runner
        
        return super().create(validated_data)


class ReviewSerializer(serializers.ModelSerializer):
    """
    评价详情序列化器
    
    用于展示评价信息，包含评价用户的基本信息。
    """
    user_nickname = serializers.CharField(source='user.nickname', read_only=True)
    user_avatar = serializers.CharField(source='user.avatar', read_only=True)
    order_id = serializers.IntegerField(source='order.id', read_only=True)
    
    class Meta:
        model = Review
        fields = [
            'id', 'order_id', 'rating', 'content',
            'user_nickname', 'user_avatar', 'created_at'
        ]
        read_only_fields = fields


class RunnerReviewListSerializer(serializers.ModelSerializer):
    """
    跑腿员评价列表序列化器
    
    用于展示跑腿员收到的评价列表。
    """
    user_nickname = serializers.CharField(source='user.nickname', read_only=True)
    user_avatar = serializers.CharField(source='user.avatar', read_only=True)
    
    class Meta:
        model = Review
        fields = [
            'id', 'rating', 'content',
            'user_nickname', 'user_avatar', 'created_at'
        ]
        read_only_fields = fields


class RunnerRatingSerializer(serializers.Serializer):
    """
    跑腿员评分统计序列化器
    
    用于展示跑腿员的评分统计信息。
    """
    runner_id = serializers.IntegerField()
    average_rating = serializers.FloatField(allow_null=True)
    review_count = serializers.IntegerField()
