"""
通知模型
校园快递代取平台 - 通知模块

用于记录和管理系统内的各类通知消息，包括：
- 订单状态变更通知
- 跑腿员申请审核结果通知
- 新订单通知（给跑腿员）
"""

from django.db import models
from django.conf import settings


class Notification(models.Model):
    """
    通知模型
    
    记录发送给用户的各类通知消息。
    
    通知类型:
    - order_accepted: 订单被接单
    - order_picked: 快递已取件
    - order_delivered: 快递已送达
    - runner_approved: 跑腿员申请通过
    - runner_rejected: 跑腿员申请被拒绝
    - new_order: 新订单通知（给跑腿员）
    - order_cancelled: 订单已取消
    - cancel_request: 用户申请取消订单
    """
    # 通知类型常量
    TYPE_ORDER_ACCEPTED = 'order_accepted'      # 订单被接单
    TYPE_ORDER_PICKED = 'order_picked'          # 快递已取件
    TYPE_ORDER_DELIVERED = 'order_delivered'    # 快递已送达
    TYPE_RUNNER_APPROVED = 'runner_approved'    # 跑腿员申请通过
    TYPE_RUNNER_REJECTED = 'runner_rejected'    # 跑腿员申请被拒绝
    TYPE_NEW_ORDER = 'new_order'                # 新订单通知
    TYPE_ORDER_CANCELLED = 'order_cancelled'    # 订单已取消
    TYPE_CANCEL_REQUEST = 'cancel_request'      # 用户申请取消订单
    
    TYPE_CHOICES = (
        (TYPE_ORDER_ACCEPTED, '订单被接单'),
        (TYPE_ORDER_PICKED, '快递已取件'),
        (TYPE_ORDER_DELIVERED, '快递已送达'),
        (TYPE_RUNNER_APPROVED, '跑腿员申请通过'),
        (TYPE_RUNNER_REJECTED, '跑腿员申请被拒绝'),
        (TYPE_NEW_ORDER, '新订单通知'),
        (TYPE_ORDER_CANCELLED, '订单已取消'),
        (TYPE_CANCEL_REQUEST, '用户申请取消'),
    )
    
    # 接收通知的用户
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications',
        verbose_name='接收用户'
    )
    
    # 通知内容
    title = models.CharField('通知标题', max_length=64)
    content = models.TextField('通知内容')
    notification_type = models.CharField(
        '通知类型',
        max_length=32,
        choices=TYPE_CHOICES
    )
    
    # 关联订单（可选，部分通知与订单相关）
    order = models.ForeignKey(
        'orders.Order',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='notifications',
        verbose_name='关联订单'
    )
    
    # 状态
    is_read = models.BooleanField('是否已读', default=False)
    
    # 时间戳
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    read_at = models.DateTimeField('阅读时间', null=True, blank=True)
    
    class Meta:
        db_table = 'notifications'
        verbose_name = '通知'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'is_read']),
            models.Index(fields=['user', '-created_at']),
        ]
    
    def __str__(self):
        return f'{self.title} - {self.user}'
    
    def mark_as_read(self):
        """标记通知为已读"""
        if not self.is_read:
            from django.utils import timezone
            self.is_read = True
            self.read_at = timezone.now()
            self.save(update_fields=['is_read', 'read_at'])
