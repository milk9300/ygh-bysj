"""
人脸认证模型
校园快递代取平台 - 人脸特征存储模型
"""

from django.db import models
from django.conf import settings
import uuid


class FaceRecognitionTask(models.Model):
    """
    人脸识别异步任务模型
    用于跟踪人脸识别任务的状态和结果
    """
    STATUS_PENDING = 'pending'      # 等待处理
    STATUS_PROCESSING = 'processing'  # 处理中
    STATUS_SUCCESS = 'success'      # 成功
    STATUS_FAILED = 'failed'        # 失败
    
    STATUS_CHOICES = [
        (STATUS_PENDING, '等待处理'),
        (STATUS_PROCESSING, '处理中'),
        (STATUS_SUCCESS, '成功'),
        (STATUS_FAILED, '失败'),
    ]
    
    TASK_TYPE_LOGIN = 'login'       # 人脸登录
    TASK_TYPE_REGISTER = 'register'  # 人脸注册
    
    TASK_TYPE_CHOICES = [
        (TASK_TYPE_LOGIN, '人脸登录'),
        (TASK_TYPE_REGISTER, '人脸注册'),
    ]
    
    task_id = models.UUIDField('任务ID', default=uuid.uuid4, unique=True, editable=False)
    task_type = models.CharField('任务类型', max_length=20, choices=TASK_TYPE_CHOICES)
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    
    # 输入数据
    face_image = models.CharField('人脸照片路径', max_length=255)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name='关联用户'
    )
    
    # 输出结果
    result_data = models.JSONField('结果数据', null=True, blank=True)
    error_message = models.TextField('错误信息', null=True, blank=True)
    
    # 时间记录
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    started_at = models.DateTimeField('开始处理时间', null=True, blank=True)
    completed_at = models.DateTimeField('完成时间', null=True, blank=True)
    
    class Meta:
        db_table = 'face_recognition_tasks'
        verbose_name = '人脸识别任务'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['task_id']),
            models.Index(fields=['status', 'created_at']),
        ]
    
    def __str__(self):
        return f'{self.get_task_type_display()} - {self.task_id} - {self.get_status_display()}'


class FaceFeature(models.Model):
    """
    用户人脸特征模型
    存储用户的人脸特征向量，用于人脸识别登录
    """
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='face_feature',
        verbose_name='用户'
    )
    # 人脸特征向量，使用 pickle 序列化的 128 维 numpy 数组
    face_encoding = models.BinaryField('人脸特征向量')
    # 原始人脸照片路径，用于备份和调试
    face_image = models.CharField('人脸照片路径', max_length=255)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'face_features'
        verbose_name = '人脸特征'
        verbose_name_plural = verbose_name

    def __str__(self):
        return f'{self.user.nickname or self.user.username} 的人脸特征'
