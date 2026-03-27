"""
用户模型
校园快递代取平台 - 用户模块模型
"""

from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models


class UserManager(BaseUserManager):
    """用户管理器"""
    
    def create_user(self, openid=None, password=None, **extra_fields):
        if not openid and not extra_fields.get('username'):
            raise ValueError('必须提供 openid 或 username')
        user = self.model(openid=openid, **extra_fields)
        if password:
            user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, username, password=None, **extra_fields):
        extra_fields.setdefault('role', 2)
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(openid=None, password=password, username=username, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """
    自定义用户模型
    """
    ROLE_CHOICES = (
        (0, '普通用户'),
        (1, '跑腿员'),
        (2, '管理员'),
    )
    
    openid = models.CharField('微信OpenID', max_length=64, unique=True, null=True, blank=True)
    username = models.CharField('用户名', max_length=64, unique=True, null=True, blank=True)
    nickname = models.CharField('昵称', max_length=64, blank=True, default='')
    avatar = models.CharField('头像', max_length=512, blank=True, default='')
    phone = models.CharField('手机号', max_length=11, blank=True, default='')
    real_name = models.CharField('真实姓名', max_length=32, blank=True, default='')
    student_id = models.CharField('学号', max_length=32, blank=True, default='')
    role = models.IntegerField('角色', choices=ROLE_CHOICES, default=0)
    dormitory = models.ForeignKey(
        'locations.Dormitory', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        verbose_name='宿舍楼'
    )
    room_number = models.CharField('房间号', max_length=16, blank=True, default='')
    is_active = models.BooleanField('是否激活', default=True)
    is_staff = models.BooleanField('是否员工', default=False)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    objects = UserManager()
    
    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = []
    
    class Meta:
        db_table = 'users'
        verbose_name = '用户'
        verbose_name_plural = verbose_name
    
    def __str__(self):
        return self.nickname or self.username or f'用户{self.id}'
    
    @property
    def is_profile_complete(self):
        """检查用户信息是否完整"""
        return bool(self.phone and self.dormitory_id)



class RunnerApplication(models.Model):
    """
    跑腿员申请模型
    用于记录用户申请成为跑腿员的信息
    """
    STATUS_CHOICES = (
        (0, '待审核'),
        (1, '已通过'),
        (2, '已拒绝'),
    )
    
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='runner_applications',
        verbose_name='申请用户'
    )
    real_name = models.CharField('真实姓名', max_length=32)
    student_id = models.CharField('学号', max_length=32)
    phone = models.CharField('联系电话', max_length=11)
    id_card_image = models.CharField('学生证照片路径', max_length=255, blank=True, default='')
    status = models.IntegerField('审核状态', choices=STATUS_CHOICES, default=0)
    reject_reason = models.CharField('拒绝原因', max_length=255, blank=True, default='')
    created_at = models.DateTimeField('申请时间', auto_now_add=True)
    reviewed_at = models.DateTimeField('审核时间', null=True, blank=True)
    reviewed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_applications',
        verbose_name='审核人'
    )
    
    class Meta:
        db_table = 'runner_applications'
        verbose_name = '跑腿员申请'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
    
    def __str__(self):
        return f'{self.user.nickname or self.user.username} - {self.get_status_display()}'
