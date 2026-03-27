"""
人脸认证视图
校园快递代取平台 - 人脸认证 API 接口
"""

import os
import uuid
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework_simplejwt.tokens import RefreshToken
from django.conf import settings
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile

from apps.users.serializers import UserSerializer
from utils.response import success_response, error_response, ErrorCode
from utils.permissions import IsAdmin
from .models import FaceFeature, FaceRecognitionTask
from .serializers import (
    FaceRegisterSerializer,
    FaceLoginSerializer,
)
from .services import (
    face_auth_service,
    NoFaceDetectedError,
    MultipleFacesError,
    FaceRecognitionError,
)


class FaceRegisterView(APIView):
    """
    人脸注册接口
    POST /api/face-auth/register/
    
    将人脸绑定到当前登录用户，用于后续人脸登录。
    用户需要先通过其他方式（如微信登录）登录后才能注册人脸。
    
    请求参数：
    - face_image: 人脸照片路径（通过 /api/users/upload-image/ 上传获取）
    
    返回：
    - 成功：人脸绑定成功信息
    - 失败：错误原因（未检测到人脸、多张人脸等）
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        serializer = FaceRegisterSerializer(data=request.data)
        if not serializer.is_valid():
            return error_response(
                code=ErrorCode.PARAM_ERROR,
                message='参数错误',
                data=serializer.errors
            )
        
        face_image = serializer.validated_data['face_image']
        user = request.user
        
        try:
            # 注册人脸
            face_feature = face_auth_service.register_face(user, face_image)
            
            # 判断是新注册还是更新
            is_update = FaceFeature.objects.filter(user=user).count() > 0
            
            return success_response(
                data={
                    'face_image': face_feature.face_image,
                    'created_at': face_feature.created_at.isoformat(),
                },
                message='人脸更新成功' if is_update else '人脸注册成功'
            )
            
        except NoFaceDetectedError as e:
            return error_response(
                code=ErrorCode.PARAM_ERROR,
                message=str(e)
            )
        except MultipleFacesError as e:
            return error_response(
                code=ErrorCode.PARAM_ERROR,
                message=str(e)
            )
        except FileNotFoundError as e:
            return error_response(
                code=ErrorCode.PARAM_ERROR,
                message='照片文件不存在，请重新上传'
            )
        except FaceRecognitionError as e:
            return error_response(
                code=ErrorCode.PARAM_ERROR,
                message=f'人脸识别失败: {str(e)}'
            )


class FaceLoginView(APIView):
    """
    人脸登录接口（异步版本）
    POST /api/face-auth/login/
    
    通过人脸识别进行登录，采用异步处理避免超时。
    
    流程：
    1. 提交人脸照片，立即返回任务 ID
    2. 后台异步处理人脸识别
    3. 前端轮询查询任务状态和结果
    
    请求参数：
    - face_image: 人脸照片路径（通过 /api/users/upload-image/ 上传获取）
    
    返回：
    - task_id: 任务 ID，用于查询结果
    - status: 任务状态（pending/processing/success/failed）
    """
    permission_classes = [AllowAny]
    
    def post(self, request):
        serializer = FaceLoginSerializer(data=request.data)
        if not serializer.is_valid():
            return error_response(
                code=ErrorCode.PARAM_ERROR,
                message='参数错误',
                data=serializer.errors
            )
        
        face_image = serializer.validated_data['face_image']
        
        # 创建异步任务
        task = FaceRecognitionTask.objects.create(
            task_type=FaceRecognitionTask.TASK_TYPE_LOGIN,
            face_image=face_image,
            status=FaceRecognitionTask.STATUS_PENDING
        )
        
        # 启动异步处理
        face_auth_service.process_task_async(str(task.task_id))
        
        return success_response(
            data={
                'task_id': str(task.task_id),
                'status': task.status,
            },
            message='任务已创建，正在处理中'
        )


class FaceLoginTaskStatusView(APIView):
    """
    查询人脸登录任务状态
    GET /api/face-auth/login/status/<task_id>/
    
    用于轮询查询异步任务的处理状态和结果。
    
    返回：
    - status: 任务状态
      - pending: 等待处理
      - processing: 处理中
      - success: 成功（返回 token 和用户信息）
      - failed: 失败（返回错误信息）
    - result: 处理结果（成功时）
    - error: 错误信息（失败时）
    """
    permission_classes = [AllowAny]
    
    def get(self, request, task_id):
        try:
            task = FaceRecognitionTask.objects.get(task_id=task_id)
        except FaceRecognitionTask.DoesNotExist:
            return error_response(
                code=ErrorCode.PARAM_ERROR,
                message='任务不存在'
            )
        
        response_data = {
            'task_id': str(task.task_id),
            'status': task.status,
            'created_at': task.created_at.isoformat(),
        }
        
        if task.status == FaceRecognitionTask.STATUS_SUCCESS:
            response_data['result'] = task.result_data
            return success_response(
                data=response_data,
                message='人脸登录成功'
            )
        elif task.status == FaceRecognitionTask.STATUS_FAILED:
            response_data['error'] = task.error_message
            # 任务失败时也返回 code=0，让前端通过 status 字段判断
            return success_response(
                data=response_data,
                message=task.error_message or '人脸识别失败'
            )
        else:
            # pending 或 processing
            return success_response(
                data=response_data,
                message='处理中，请稍候'
            )


class FaceStatusView(APIView):
    """
    人脸绑定状态查询接口
    GET /api/face-auth/status/
    
    查询当前登录用户是否已绑定人脸。
    
    返回：
    - has_face: 是否已绑定人脸
    - face_image: 人脸照片路径（如已绑定）
    - created_at: 绑定时间（如已绑定）
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        user = request.user
        
        try:
            face_feature = FaceFeature.objects.get(user=user)
            return success_response(
                data={
                    'has_face': True,
                    'face_image': face_feature.face_image,
                    'created_at': face_feature.created_at.isoformat(),
                    'updated_at': face_feature.updated_at.isoformat(),
                }
            )
        except FaceFeature.DoesNotExist:
            return success_response(
                data={
                    'has_face': False,
                    'face_image': None,
                    'created_at': None,
                    'updated_at': None,
                }
            )


class FaceDeleteView(APIView):
    """
    删除人脸绑定接口
    DELETE /api/face-auth/delete/
    
    删除当前登录用户的人脸绑定。
    删除后用户将无法使用人脸登录，需要重新注册。
    """
    permission_classes = [IsAuthenticated]
    
    def delete(self, request):
        user = request.user
        
        success = face_auth_service.delete_face(user)
        
        if success:
            return success_response(message='人脸绑定已删除')
        else:
            return error_response(
                code=ErrorCode.PARAM_ERROR,
                message='您尚未绑定人脸'
            )



class FaceImageUploadView(APIView):
    """
    人脸图片上传接口（公开）
    POST /api/face-auth/upload/
    
    用于人脸登录时上传图片，无需登录即可调用。
    与 /api/users/upload-image/ 不同，此接口不需要认证。
    
    请求：multipart/form-data，字段名 file
    返回：上传后的图片路径
    """
    permission_classes = [AllowAny]
    parser_classes = [MultiPartParser, FormParser]
    
    # 允许的图片类型
    ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png'}
    # 最大文件大小（5MB）
    MAX_FILE_SIZE = 5 * 1024 * 1024
    
    def post(self, request):
        file = request.FILES.get('file')
        
        if not file:
            return error_response(
                code=ErrorCode.PARAM_ERROR,
                message='请选择要上传的图片'
            )
        
        # 验证文件大小
        if file.size > self.MAX_FILE_SIZE:
            return error_response(
                code=ErrorCode.PARAM_ERROR,
                message='图片大小不能超过5MB'
            )
        
        # 验证文件类型
        file_ext = file.name.split('.')[-1].lower() if '.' in file.name else ''
        if file_ext not in self.ALLOWED_EXTENSIONS:
            return error_response(
                code=ErrorCode.PARAM_ERROR,
                message=f'不支持的图片格式，仅支持: {", ".join(self.ALLOWED_EXTENSIONS)}'
            )
        
        # 生成唯一文件名
        unique_filename = f"{uuid.uuid4().hex}.{file_ext}"
        # 存储到 face_login 目录
        file_path = f"uploads/face_login/{unique_filename}"
        
        # 保存文件
        saved_path = default_storage.save(file_path, ContentFile(file.read()))
        
        # 构建访问路径
        file_url = f"{settings.MEDIA_URL}{saved_path}"
        
        return success_response(
            data={
                'url': file_url,
                'filename': unique_filename,
            },
            message='上传成功'
        )



class AdminFaceStatsView(APIView):
    """
    管理员查看人脸绑定统计
    GET /api/face-auth/admin/stats/
    """
    permission_classes = [IsAuthenticated, IsAdmin]
    
    def get(self, request):
        from apps.users.models import User
        
        total_users = User.objects.count()
        bound_users = FaceFeature.objects.count()
        unbound_users = total_users - bound_users
        
        return success_response(
            data={
                'total_users': total_users,
                'bound_users': bound_users,
                'unbound_users': unbound_users
            }
        )


class AdminUserFaceView(APIView):
    """
    管理员查看/删除指定用户的人脸
    GET /api/face-auth/admin/users/<user_id>/face/ - 查看用户人脸
    DELETE /api/face-auth/admin/users/<user_id>/face/ - 删除用户人脸
    """
    permission_classes = [IsAuthenticated, IsAdmin]
    
    def get(self, request, user_id):
        """查看指定用户的人脸绑定状态"""
        try:
            face_feature = FaceFeature.objects.get(user_id=user_id)
            return success_response(
                data={
                    'has_face': True,
                    'face_image': face_feature.face_image,
                    'created_at': face_feature.created_at.isoformat(),
                    'updated_at': face_feature.updated_at.isoformat(),
                }
            )
        except FaceFeature.DoesNotExist:
            return success_response(
                data={
                    'has_face': False,
                    'face_image': None,
                    'created_at': None,
                    'updated_at': None,
                }
            )
    
    def delete(self, request, user_id):
        """删除指定用户的人脸绑定"""
        try:
            face_feature = FaceFeature.objects.get(user_id=user_id)
            face_feature.delete()
            return success_response(message='删除成功')
        except FaceFeature.DoesNotExist:
            return error_response(
                code=ErrorCode.PARAM_ERROR,
                message='该用户未绑定人脸'
            )
