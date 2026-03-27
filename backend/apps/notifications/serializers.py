"""
通知序列化器
校园快递代取平台 - 通知模块
"""

from rest_framework import serializers
from .models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    """
    通知序列化器
    
    用于通知列表和详情展示
    """
    type_display = serializers.CharField(
        source='get_notification_type_display',
        read_only=True
    )
    order_id = serializers.IntegerField(
        source='order.id',
        read_only=True,
        allow_null=True
    )
    
    class Meta:
        model = Notification
        fields = [
            'id',
            'title',
            'content',
            'notification_type',
            'type_display',
            'order_id',
            'is_read',
            'created_at',
            'read_at',
        ]
        read_only_fields = fields


class NotificationListSerializer(serializers.ModelSerializer):
    """
    通知列表序列化器（简化版）
    
    用于通知列表展示，减少数据传输量
    """
    type_display = serializers.CharField(
        source='get_notification_type_display',
        read_only=True
    )
    order = serializers.IntegerField(
        source='order.id',
        read_only=True,
        allow_null=True
    )
    
    class Meta:
        model = Notification
        fields = [
            'id',
            'title',
            'content',
            'notification_type',
            'type_display',
            'order',
            'is_read',
            'created_at',
        ]
        read_only_fields = fields


class MarkReadSerializer(serializers.Serializer):
    """
    标记已读序列化器
    
    支持批量标记已读
    """
    notification_ids = serializers.ListField(
        child=serializers.IntegerField(),
        required=False,
        help_text='要标记为已读的通知ID列表，不传则标记所有未读通知'
    )
