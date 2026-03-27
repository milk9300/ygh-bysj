"""
用户视图
校园快递代取平台 - 用户模块视图
"""

import os
import uuid
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.parsers import MultiPartParser, FormParser
from django.contrib.auth import authenticate
from django.conf import settings
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile

from .models import User
from .serializers import (
    UserSerializer,
    UserProfileUpdateSerializer,
    WeChatLoginSerializer,
    AdminLoginSerializer,
)
from utils.response import success_response, error_response, ErrorCode
from utils.wechat import wechat_api, WeChatAPIError


class WeChatLoginView(APIView):
    """
    微信小程序登录接口
    POST /api/users/wechat-login/
    """
    permission_classes = [AllowAny]
    
    def post(self, request):
        serializer = WeChatLoginSerializer(data=request.data)
        if not serializer.is_valid():
            return error_response(
                code=ErrorCode.PARAM_ERROR,
                message='参数错误',
                data=serializer.errors
            )
        
        code = serializer.validated_data['code']
        nickname = serializer.validated_data.get('nickname', '')
        avatar = serializer.validated_data.get('avatar', '')
        
        try:
            # 调用微信接口获取 openid
            wechat_result = wechat_api.code2session(code)
            openid = wechat_result.get('openid')
            
            if not openid:
                return error_response(
                    code=ErrorCode.PARAM_ERROR,
                    message='微信登录失败，无法获取用户标识'
                )
            
            # 查找或创建用户
            user, created = User.objects.get_or_create(
                openid=openid,
                defaults={
                    'nickname': nickname,
                    'avatar': avatar,
                }
            )
            
            # 如果是已存在用户且传入了新的昵称/头像，更新信息
            if not created and (nickname or avatar):
                if nickname and not user.nickname:
                    user.nickname = nickname
                if avatar and not user.avatar:
                    user.avatar = avatar
                user.save(update_fields=['nickname', 'avatar'])
            
            # 生成 JWT token
            refresh = RefreshToken.for_user(user)
            
            return success_response(
                data={
                    'token': str(refresh.access_token),
                    'refresh_token': str(refresh),
                    'user': UserSerializer(user).data,
                    'is_new_user': created,
                },
                message='登录成功'
            )
            
        except WeChatAPIError as e:
            return error_response(
                code=ErrorCode.PARAM_ERROR,
                message=f'微信登录失败: {e.message}'
            )


class AdminLoginView(APIView):
    """
    管理员登录接口
    POST /api/users/admin-login/
    """
    permission_classes = [AllowAny]
    
    def post(self, request):
        serializer = AdminLoginSerializer(data=request.data)
        if not serializer.is_valid():
            return error_response(
                code=ErrorCode.PARAM_ERROR,
                message='参数错误',
                data=serializer.errors
            )
        
        username = serializer.validated_data['username']
        password = serializer.validated_data['password']
        
        # 验证用户名密码
        user = authenticate(username=username, password=password)
        
        if not user:
            return error_response(
                code=ErrorCode.PARAM_ERROR,
                message='用户名或密码错误'
            )
        
        if user.role != 2:
            return error_response(
                code=ErrorCode.PARAM_ERROR,
                message='该账户不是管理员'
            )
        
        # 生成 JWT token
        refresh = RefreshToken.for_user(user)
        
        return success_response(
            data={
                'token': str(refresh.access_token),
                'refresh_token': str(refresh),
                'user': UserSerializer(user).data,
            },
            message='登录成功'
        )


class UserProfileView(APIView):
    """
    用户信息接口
    GET /api/users/profile/ - 获取当前用户信息
    PUT /api/users/profile/ - 更新当前用户信息
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """获取当前用户信息"""
        user = request.user
        serializer = UserSerializer(user)
        return success_response(data=serializer.data)
    
    def put(self, request):
        """更新当前用户信息"""
        user = request.user
        serializer = UserProfileUpdateSerializer(user, data=request.data, partial=True)
        
        if not serializer.is_valid():
            return error_response(
                code=ErrorCode.PARAM_ERROR,
                message='参数错误',
                data=serializer.errors
            )
        
        serializer.save()
        
        # 返回更新后的完整用户信息
        return success_response(
            data=UserSerializer(user).data,
            message='更新成功'
        )


from .models import RunnerApplication
from .serializers import (
    RunnerApplicationCreateSerializer,
    RunnerApplicationSerializer,
)


class RunnerApplicationView(APIView):
    """
    跑腿员申请接口
    POST /api/users/runner-apply/ - 提交跑腿员申请
    GET /api/users/runner-apply/ - 查询申请状态
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """查询当前用户的跑腿员申请状态"""
        user = request.user
        
        # 获取用户最新的申请记录
        application = RunnerApplication.objects.filter(user=user).order_by('-created_at').first()
        
        if not application:
            return success_response(
                data={
                    'has_application': False,
                    'application': None
                },
                message='暂无申请记录'
            )
        
        serializer = RunnerApplicationSerializer(application)
        return success_response(
            data={
                'has_application': True,
                'application': serializer.data
            }
        )
    
    def post(self, request):
        """提交跑腿员申请"""
        serializer = RunnerApplicationCreateSerializer(
            data=request.data,
            context={'request': request}
        )
        
        if not serializer.is_valid():
            return error_response(
                code=ErrorCode.PARAM_ERROR,
                message='参数错误',
                data=serializer.errors
            )
        
        application = serializer.save()
        
        return success_response(
            data=RunnerApplicationSerializer(application).data,
            message='申请提交成功，请等待审核'
        )


from django.utils import timezone
from rest_framework.pagination import PageNumberPagination
from utils.permissions import IsAdmin
from utils.notifications import notify_runner_approved, notify_runner_rejected
from .serializers import RunnerApplicationReviewSerializer


class RunnerApplicationListView(APIView):
    """
    跑腿员申请列表接口（管理员）
    GET /api/users/admin/runner-applications/ - 获取申请列表
    """
    permission_classes = [IsAuthenticated, IsAdmin]
    
    def get(self, request):
        """获取跑腿员申请列表"""
        # 获取查询参数
        status_filter = request.query_params.get('status', None)
        
        # 构建查询
        queryset = RunnerApplication.objects.select_related('user', 'reviewed_by')
        
        if status_filter is not None and status_filter != '':
            try:
                status_filter = int(status_filter)
                queryset = queryset.filter(status=status_filter)
            except ValueError:
                pass
        
        # 分页
        paginator = PageNumberPagination()
        paginator.page_size = request.query_params.get('page_size', 10)
        page = paginator.paginate_queryset(queryset, request)
        
        serializer = RunnerApplicationSerializer(page, many=True)
        
        return success_response(
            data={
                'count': paginator.page.paginator.count,
                'results': serializer.data
            }
        )


class RunnerApplicationReviewView(APIView):
    """
    跑腿员申请审核接口（管理员）
    POST /api/users/admin/runner-applications/<id>/review/ - 审核申请
    """
    permission_classes = [IsAuthenticated, IsAdmin]
    
    def post(self, request, pk):
        """审核跑腿员申请"""
        # 获取申请记录
        try:
            application = RunnerApplication.objects.select_related('user').get(pk=pk)
        except RunnerApplication.DoesNotExist:
            return error_response(
                code=ErrorCode.PARAM_ERROR,
                message='申请记录不存在'
            )
        
        # 检查申请状态
        if application.status != 0:
            return error_response(
                code=ErrorCode.PARAM_ERROR,
                message='该申请已被审核，无法重复操作'
            )
        
        # 验证请求数据
        serializer = RunnerApplicationReviewSerializer(data=request.data)
        if not serializer.is_valid():
            return error_response(
                code=ErrorCode.PARAM_ERROR,
                message='参数错误',
                data=serializer.errors
            )
        
        action = serializer.validated_data['action']
        reject_reason = serializer.validated_data.get('reject_reason', '')
        
        # 执行审核操作
        if action == 'approve':
            # 通过申请
            application.status = 1
            application.reviewed_at = timezone.now()
            application.reviewed_by = request.user
            application.save()
            
            # 更新用户角色为跑腿员
            user = application.user
            user.role = 1
            # 同时更新用户的真实姓名、学号、手机号
            user.real_name = application.real_name
            user.student_id = application.student_id
            if not user.phone:
                user.phone = application.phone
            user.save()
            
            # 通知用户申请已通过 (Requirements: 10.4)
            try:
                notify_runner_approved(user)
            except Exception:
                pass
            
            message = '申请已通过，用户已升级为跑腿员'
        else:
            # 拒绝申请
            application.status = 2
            application.reject_reason = reject_reason
            application.reviewed_at = timezone.now()
            application.reviewed_by = request.user
            application.save()
            
            # 通知用户申请被拒绝 (Requirements: 10.4)
            try:
                notify_runner_rejected(application.user, reject_reason)
            except Exception:
                pass
            
            message = '申请已拒绝'
        
        return success_response(
            data=RunnerApplicationSerializer(application).data,
            message=message
        )


class RunnerApplicationDetailView(APIView):
    """
    跑腿员申请详情接口（管理员）
    GET /api/users/admin/runner-applications/<id>/ - 获取申请详情
    """
    permission_classes = [IsAuthenticated, IsAdmin]
    
    def get(self, request, pk):
        """获取申请详情"""
        try:
            application = RunnerApplication.objects.select_related('user', 'reviewed_by').get(pk=pk)
        except RunnerApplication.DoesNotExist:
            return error_response(
                code=ErrorCode.PARAM_ERROR,
                message='申请记录不存在'
            )
        
        serializer = RunnerApplicationSerializer(application)
        return success_response(data=serializer.data)


# ==================== 管理员模块 ====================
from django.db.models import Sum, Count, Q
from django.db.models.functions import TruncDate
from apps.orders.models import Order
from apps.wallet.models import Transaction
from .serializers import UserAdminListSerializer, UserAdminDetailSerializer


class AdminDashboardView(APIView):
    """
    管理员数据统计仪表盘接口
    GET /api/users/admin/dashboard/ - 获取统计数据
    
    Requirements: 7.1
    """
    permission_classes = [IsAuthenticated, IsAdmin]
    
    def get(self, request):
        """获取数据统计"""
        # 用户统计
        total_users = User.objects.count()
        normal_users = User.objects.filter(role=0).count()
        runners = User.objects.filter(role=1).count()
        admins = User.objects.filter(role=2).count()
        
        # 今日新增用户
        from datetime import date
        today = date.today()
        today_new_users = User.objects.filter(created_at__date=today).count()
        
        # 订单统计
        total_orders = Order.objects.count()
        pending_orders = Order.objects.filter(status=Order.STATUS_PENDING).count()
        in_progress_orders = Order.objects.filter(
            status__in=[Order.STATUS_ACCEPTED, Order.STATUS_PICKED, Order.STATUS_DELIVERED]
        ).count()
        completed_orders = Order.objects.filter(status=Order.STATUS_COMPLETED).count()
        cancelled_orders = Order.objects.filter(status=Order.STATUS_CANCELLED).count()
        
        # 今日订单
        today_orders = Order.objects.filter(created_at__date=today).count()
        today_completed = Order.objects.filter(
            status=Order.STATUS_COMPLETED,
            completed_at__date=today
        ).count()
        
        # 收入统计（已完成订单的总金额）
        total_income = Order.objects.filter(
            status=Order.STATUS_COMPLETED
        ).aggregate(total=Sum('price'))['total'] or 0
        
        # 今日收入
        today_income = Order.objects.filter(
            status=Order.STATUS_COMPLETED,
            completed_at__date=today
        ).aggregate(total=Sum('price'))['total'] or 0
        
        # 总佣金支出
        total_commission = Order.objects.filter(
            status=Order.STATUS_COMPLETED
        ).aggregate(total=Sum('commission'))['total'] or 0
        
        # 待审核跑腿员申请数
        pending_applications = RunnerApplication.objects.filter(status=0).count()
        
        return success_response(data={
            'user_stats': {
                'total': total_users,
                'normal_users': normal_users,
                'runners': runners,
                'admins': admins,
                'today_new': today_new_users,
            },
            'order_stats': {
                'total': total_orders,
                'pending': pending_orders,
                'in_progress': in_progress_orders,
                'completed': completed_orders,
                'cancelled': cancelled_orders,
                'today_orders': today_orders,
                'today_completed': today_completed,
            },
            'income_stats': {
                'total_income': str(total_income),
                'today_income': str(today_income),
                'total_commission': str(total_commission),
            },
            'pending_applications': pending_applications,
        })


class AdminUserListView(APIView):
    """
    用户管理列表接口（管理员）
    GET /api/users/admin/users/ - 获取用户列表
    
    支持查询参数：
    - search: 搜索关键词（昵称、手机号、学号）
    - role: 角色筛选（0=普通用户, 1=跑腿员, 2=管理员）
    - page: 页码
    - page_size: 每页数量
    
    Requirements: 7.2
    """
    permission_classes = [IsAuthenticated, IsAdmin]
    
    def get(self, request):
        """获取用户列表"""
        queryset = User.objects.select_related('dormitory').all()
        
        # 搜索筛选
        search = request.query_params.get('search', '').strip()
        if search:
            queryset = queryset.filter(
                Q(nickname__icontains=search) |
                Q(phone__icontains=search) |
                Q(student_id__icontains=search) |
                Q(real_name__icontains=search)
            )
        
        # 角色筛选
        role = request.query_params.get('role')
        if role is not None and role != '':
            try:
                role = int(role)
                queryset = queryset.filter(role=role)
            except ValueError:
                pass
        
        # 排序
        queryset = queryset.order_by('-created_at')
        
        # 分页
        paginator = PageNumberPagination()
        paginator.page_size = int(request.query_params.get('page_size', 10))
        page = paginator.paginate_queryset(queryset, request)
        
        serializer = UserAdminListSerializer(page, many=True)
        
        return success_response(data={
            'count': paginator.page.paginator.count,
            'results': serializer.data
        })


class AdminUserDetailView(APIView):
    """
    用户管理详情接口（管理员）
    GET /api/users/admin/users/<id>/ - 获取用户详情
    
    Requirements: 7.2
    """
    permission_classes = [IsAuthenticated, IsAdmin]
    
    def get(self, request, pk):
        """获取用户详情"""
        try:
            user = User.objects.select_related('dormitory').get(pk=pk)
        except User.DoesNotExist:
            return error_response(
                code=ErrorCode.PARAM_ERROR,
                message='用户不存在'
            )
        
        serializer = UserAdminDetailSerializer(user)
        return success_response(data=serializer.data)


class MockLoginView(APIView):
    """
    模拟登录接口（仅用于本地开发测试）
    POST /api/users/mock-login/
    
    用于创建多个测试用户，方便测试用户端和跑腿员端的交互流程。
    
    请求参数：
    - mock_id: 模拟用户标识（如 "user1", "runner1"），用于生成唯一的 openid
    - nickname: 昵称（可选）
    - role: 角色（可选，0=普通用户, 1=跑腿员）
    
    预设测试账号：
    - test_user_1: 普通用户1
    - test_user_2: 普通用户2
    - test_runner_1: 跑腿员1
    - test_runner_2: 跑腿员2
    """
    permission_classes = [AllowAny]
    
    # 预设测试账号配置
    PRESET_ACCOUNTS = {
        'test_user_1': {'nickname': '测试用户1', 'role': 0, 'phone': '13800000001'},
        'test_user_2': {'nickname': '测试用户2', 'role': 0, 'phone': '13800000002'},
        'test_runner_1': {'nickname': '测试跑腿员1', 'role': 1, 'phone': '13800000011', 'real_name': '张三'},
        'test_runner_2': {'nickname': '测试跑腿员2', 'role': 1, 'phone': '13800000012', 'real_name': '李四'},
    }
    
    def get(self, request):
        """获取可用的测试账号列表"""
        accounts = []
        for mock_id, config in self.PRESET_ACCOUNTS.items():
            accounts.append({
                'mock_id': mock_id,
                'nickname': config['nickname'],
                'role': config['role'],
                'role_display': '跑腿员' if config['role'] == 1 else '普通用户'
            })
        return success_response(
            data={'accounts': accounts},
            message='获取测试账号列表成功'
        )
    
    def post(self, request):
        """模拟登录"""
        mock_id = request.data.get('mock_id', '').strip()
        
        if not mock_id:
            return error_response(
                code=ErrorCode.PARAM_ERROR,
                message='请提供 mock_id 参数'
            )
        
        # 生成模拟 openid
        mock_openid = f'mock_openid_{mock_id}'
        
        # 检查是否是预设账号
        preset_config = self.PRESET_ACCOUNTS.get(mock_id, {})
        
        # 获取或设置用户属性
        nickname = request.data.get('nickname') or preset_config.get('nickname', f'测试用户_{mock_id}')
        role = preset_config.get('role', request.data.get('role', 0))
        
        # 查找或创建用户
        user, created = User.objects.get_or_create(
            openid=mock_openid,
            defaults={
                'nickname': nickname,
                'role': role,
                'phone': preset_config.get('phone', ''),
                'real_name': preset_config.get('real_name', ''),
            }
        )
        
        # 如果是已存在用户但角色不匹配预设，更新角色（仅预设账号）
        if not created and mock_id in self.PRESET_ACCOUNTS:
            if user.role != role:
                user.role = role
                user.save(update_fields=['role'])
        
        # 生成 JWT token
        refresh = RefreshToken.for_user(user)
        
        return success_response(
            data={
                'token': str(refresh.access_token),
                'refresh_token': str(refresh),
                'user': UserSerializer(user).data,
                'is_new_user': created,
                'mock_id': mock_id,
            },
            message=f'模拟登录成功 - {nickname}'
        )


class ImageUploadView(APIView):
    """
    图片上传接口
    POST /api/users/upload-image/
    
    用于上传学生证等图片文件，返回可访问的 URL。
    解决小程序临时文件路径无法在 Web 端访问的问题。
    """
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]
    
    # 允许的图片类型
    ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png', 'gif', 'webp'}
    # 最大文件大小（5MB）
    MAX_FILE_SIZE = 5 * 1024 * 1024
    
    def post(self, request):
        """上传图片"""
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
        
        # 生成唯一文件名，避免文件名冲突
        unique_filename = f"{uuid.uuid4().hex}.{file_ext}"
        # 按用户ID分目录存储
        file_path = f"uploads/user_{request.user.id}/{unique_filename}"
        
        # 保存文件
        saved_path = default_storage.save(file_path, ContentFile(file.read()))
        
        # 构建完整的访问 URL
        # 本地开发环境使用相对路径，Django 会自动处理 MEDIA_URL
        file_url = f"{settings.MEDIA_URL}{saved_path}"
        
        return success_response(
            data={
                'url': file_url,
                'filename': unique_filename,
            },
            message='上传成功'
        )
