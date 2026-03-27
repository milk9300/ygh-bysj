"""
订单模型
校园快递代取平台 - 订单管理模块
"""

from django.db import models
from django.conf import settings
from decimal import Decimal


class Order(models.Model):
    """
    订单模型
    
    记录一次快递代取任务的完整信息，包括发单用户、跑腿员、
    取件地点、配送地点、价格、状态等。
    
    状态流转:
    - 待接单(0) → 已接单(1) / 已取消(5)
    - 已接单(1) → 已取件(2) / 申请取消中(6)
    - 申请取消中(6) → 已取消(5) / 已接单(1)
    - 已取件(2) → 已送达(3)
    - 已送达(3) → 已完成(4)
    """
    # 订单状态常量
    STATUS_PENDING = 0       # 待接单
    STATUS_ACCEPTED = 1      # 已接单
    STATUS_PICKED = 2        # 已取件
    STATUS_DELIVERED = 3     # 已送达
    STATUS_COMPLETED = 4     # 已完成
    STATUS_CANCELLED = 5     # 已取消
    STATUS_CANCEL_PENDING = 6  # 申请取消中
    
    STATUS_CHOICES = (
        (STATUS_PENDING, '待接单'),
        (STATUS_ACCEPTED, '已接单'),
        (STATUS_PICKED, '已取件'),
        (STATUS_DELIVERED, '已送达'),
        (STATUS_COMPLETED, '已完成'),
        (STATUS_CANCELLED, '已取消'),
        (STATUS_CANCEL_PENDING, '申请取消中'),
    )
    
    # 包裹类型常量
    PACKAGE_SMALL = 'small'   # 小件
    PACKAGE_LARGE = 'large'   # 大件
    PACKAGE_URGENT = 'urgent' # 紧急订单
    
    PACKAGE_TYPE_CHOICES = (
        (PACKAGE_SMALL, '小件'),
        (PACKAGE_LARGE, '大件'),
        (PACKAGE_URGENT, '紧急订单'),
    )
    
    # 进行中的订单状态（用于跑腿员接单限制判断）
    IN_PROGRESS_STATUSES = [STATUS_ACCEPTED, STATUS_PICKED, STATUS_DELIVERED]
    
    # 关联用户
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='orders',
        verbose_name='发单用户'
    )
    runner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='deliveries',
        verbose_name='跑腿员'
    )
    
    # 关联地点
    station = models.ForeignKey(
        'locations.ExpressStation',
        on_delete=models.CASCADE,
        verbose_name='快递站点'
    )
    dormitory = models.ForeignKey(
        'locations.Dormitory',
        on_delete=models.CASCADE,
        verbose_name='配送宿舍'
    )
    
    # 订单信息
    pickup_code = models.CharField('取件码', max_length=32)
    receiver_name = models.CharField('收件人姓名', max_length=32)
    address_detail = models.CharField('详细地址', max_length=128)
    remark = models.TextField('备注', blank=True, default='')
    
    # 包裹类型
    package_type = models.CharField(
        '包裹类型',
        max_length=16,
        choices=PACKAGE_TYPE_CHOICES,
        default=PACKAGE_SMALL,
        help_text='small=小件1元, large=大件2元, urgent=紧急订单自定义价格'
    )
    
    # 价格信息
    price = models.DecimalField(
        '订单金额',
        max_digits=10,
        decimal_places=2,
        help_text='用户支付的总金额'
    )
    commission = models.DecimalField(
        '跑腿员佣金',
        max_digits=10,
        decimal_places=2,
        help_text='跑腿员完成订单后获得的佣金'
    )
    
    # 订单状态
    status = models.IntegerField(
        '订单状态',
        choices=STATUS_CHOICES,
        default=STATUS_PENDING
    )
    
    # 时间戳
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    accepted_at = models.DateTimeField('接单时间', null=True, blank=True)
    picked_at = models.DateTimeField('取件时间', null=True, blank=True)
    delivered_at = models.DateTimeField('送达时间', null=True, blank=True)
    completed_at = models.DateTimeField('完成时间', null=True, blank=True)
    cancelled_at = models.DateTimeField('取消时间', null=True, blank=True)
    
    class Meta:
        db_table = 'orders'
        verbose_name = '订单'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
    
    def __str__(self):
        return f'订单#{self.id} - {self.get_status_display()}'
    
    @property
    def status_display(self):
        """获取状态显示文本"""
        return self.get_status_display()
    
    @property
    def is_in_progress(self):
        """判断订单是否在进行中"""
        return self.status in self.IN_PROGRESS_STATUSES
    
    @property
    def can_cancel(self):
        """判断订单是否可以取消"""
        return self.status in [self.STATUS_PENDING, self.STATUS_ACCEPTED]
    
    @classmethod
    def get_runner_in_progress_count(cls, runner_id):
        """
        获取跑腿员当前进行中的订单数量
        
        Args:
            runner_id: 跑腿员用户ID
            
        Returns:
            int: 进行中的订单数量
        """
        return cls.objects.filter(
            runner_id=runner_id,
            status__in=cls.IN_PROGRESS_STATUSES
        ).count()
