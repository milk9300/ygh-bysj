"""
人脸认证序列化器
校园快递代取平台 - 人脸认证模块序列化器
"""

from rest_framework import serializers
from .models import FaceFeature


class FaceRegisterSerializer(serializers.Serializer):
    """
    人脸注册序列化器
    用于验证人脸注册请求参数
    """
    face_image = serializers.CharField(
        required=True,
        help_text='人脸照片路径（通过图片上传接口获取）'
    )
    
    def validate_face_image(self, value):
        """验证图片路径"""
        if not value:
            raise serializers.ValidationError('请提供人脸照片')
        return value


class FaceLoginSerializer(serializers.Serializer):
    """
    人脸登录序列化器
    用于验证人脸登录请求参数
    """
    face_image = serializers.CharField(
        required=True,
        help_text='人脸照片路径（通过图片上传接口获取）'
    )
    
    def validate_face_image(self, value):
        """验证图片路径"""
        if not value:
            raise serializers.ValidationError('请提供人脸照片')
        return value


class FaceFeatureSerializer(serializers.ModelSerializer):
    """
    人脸特征序列化器
    用于展示人脸绑定状态
    """
    user_nickname = serializers.CharField(source='user.nickname', read_only=True)
    
    class Meta:
        model = FaceFeature
        fields = ['id', 'user', 'user_nickname', 'face_image', 'created_at', 'updated_at']
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']


class FaceStatusSerializer(serializers.Serializer):
    """
    人脸绑定状态序列化器
    """
    has_face = serializers.BooleanField(help_text='是否已绑定人脸')
    face_image = serializers.CharField(
        required=False, 
        allow_null=True,
        help_text='人脸照片路径'
    )
    created_at = serializers.DateTimeField(
        required=False, 
        allow_null=True,
        help_text='绑定时间'
    )
