"""
评价模型
校园快递代取平台 - 评价模块
"""

from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator


class Review(models.Model):
    """
    评价模型
    
    用户在订单完成后对跑腿员进行评价，包含评分（1-5星）和评价内容。
    每个订单只能评价一次。
    """
    # 关联订单（一对一关系，每个订单只能有一条评价）
    order = models.OneToOneField(
        'orders.Order',
        on_delete=models.CASCADE,
        related_name='review',
        verbose_name='关联订单'
    )
    
    # 评价用户（发单用户）
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='reviews_given',
        verbose_name='评价用户'
    )
    
    # 被评价的跑腿员
    runner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='reviews_received',
        verbose_name='被评价跑腿员'
    )
    
    # 评分（1-5星）
    rating = models.IntegerField(
        '评分',
        validators=[
            MinValueValidator(1, message='评分最低为1星'),
            MaxValueValidator(5, message='评分最高为5星')
        ],
        help_text='1-5星评分'
    )
    
    # 评价内容
    content = models.TextField(
        '评价内容',
        blank=True,
        default='',
        max_length=500,
        help_text='评价文字内容，最多500字'
    )
    
    # 时间戳
    created_at = models.DateTimeField('评价时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'reviews'
        verbose_name = '评价'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
        # 确保每个订单只能有一条评价
        constraints = [
            models.UniqueConstraint(
                fields=['order'],
                name='unique_review_per_order'
            )
        ]
    
    def __str__(self):
        return f'订单#{self.order_id}评价 - {self.rating}星'
    
    @classmethod
    def get_runner_average_rating(cls, runner_id):
        """
        计算跑腿员的平均评分
        
        Args:
            runner_id: 跑腿员用户ID
            
        Returns:
            float: 平均评分（保留一位小数），如果没有评价则返回 None
        """
        from django.db.models import Avg
        
        result = cls.objects.filter(runner_id=runner_id).aggregate(
            avg_rating=Avg('rating')
        )
        avg = result['avg_rating']
        if avg is not None:
            return round(avg, 1)
        return None
    
    @classmethod
    def get_runner_review_count(cls, runner_id):
        """
        获取跑腿员的评价数量
        
        Args:
            runner_id: 跑腿员用户ID
            
        Returns:
            int: 评价数量
        """
        return cls.objects.filter(runner_id=runner_id).count()
