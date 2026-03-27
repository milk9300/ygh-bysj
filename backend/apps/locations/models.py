"""
地点模型
校园快递代取平台 - 地点管理模块

定价规则已简化为按包裹类型统一定价：
- 小件: 1元
- 大件: 2元
- 紧急订单: 用户自定义价格（3-50元）
"""

from decimal import Decimal
from django.db import models


class ExpressStation(models.Model):
    """
    快递站点模型
    
    用于存储校园内各快递站点的信息。
    
    Attributes:
        name: 站点名称（如"菜鸟驿站"、"京东快递站"）
        address: 详细地址
        is_active: 是否启用（停用的站点不会出现在用户选择列表中）
    """
    name = models.CharField('站点名称', max_length=64)
    address = models.CharField('地址', max_length=256, blank=True, default='')
    is_active = models.BooleanField('是否启用', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'express_stations'
        verbose_name = '快递站点'
        verbose_name_plural = verbose_name
        ordering = ['name']
    
    def __str__(self):
        return self.name


class Dormitory(models.Model):
    """
    宿舍楼模型
    
    用于存储校园内各宿舍楼的信息，作为配送目的地。
    
    Attributes:
        name: 宿舍楼名称（如"1号楼"、"梅园1栋"）
        area: 所属区域（如"东区"、"西区"）
        is_active: 是否启用
    """
    name = models.CharField('宿舍楼名称', max_length=64)
    area = models.CharField('区域', max_length=64, blank=True, default='')
    is_active = models.BooleanField('是否启用', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'dormitories'
        verbose_name = '宿舍楼'
        verbose_name_plural = verbose_name
        ordering = ['area', 'name']
    
    def __str__(self):
        if self.area:
            return f'{self.area} - {self.name}'
        return self.name


class PriceRule(models.Model):
    """
    价格规则模型（保留用于管理员配置佣金比例）
    
    当前定价规则：
    - 小件: 1元
    - 大件: 2元  
    - 紧急订单: 用户自定义（3-50元）
    
    佣金比例默认 80%，可由管理员调整。
    """
    name = models.CharField('规则名称', max_length=64, default='默认价格规则')
    commission_rate = models.DecimalField(
        '佣金比例', 
        max_digits=3, 
        decimal_places=2, 
        default=Decimal('0.80'),
        help_text='跑腿员获得的佣金比例（0-1之间）'
    )
    is_active = models.BooleanField('是否启用', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'price_rules'
        verbose_name = '价格规则'
        verbose_name_plural = verbose_name
    
    def __str__(self):
        return f'{self.name} (佣金比例: {self.commission_rate * 100}%)'
    
    def save(self, *args, **kwargs):
        """
        保存时确保只有一条规则处于激活状态
        """
        if self.is_active:
            PriceRule.objects.filter(is_active=True).exclude(pk=self.pk).update(is_active=False)
        super().save(*args, **kwargs)
    
    @classmethod
    def get_active_rule(cls):
        """
        获取当前激活的价格规则
        
        Returns:
            PriceRule: 激活的价格规则，如果没有则返回 None
        """
        return cls.objects.filter(is_active=True).first()
