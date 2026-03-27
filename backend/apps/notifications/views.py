"""
通知视图
校园快递代取平台 - 通知模块视图

提供通知列表查询和标记已读功能。

Requirements: 10.1-10.5
"""

from django.utils import timezone
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.pagination import PageNumberPagination

from .models import Notification
from .serializers import (
    NotificationSerializer,
    NotificationListSerializer,
    MarkReadSerializer,
)
from utils.response import success_response, error_response, ErrorCode


class NotificationListView(APIView):
    """
    通知列表接口
    GET /api/notifications/ - 获取当前用户的通知列表
    
    支持查询参数：
    - is_read: 筛选已读/未读 (true/false)
    - type: 筛选通知类型
    - page: 页码
    - page_size: 每页数量
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """获取通知列表"""
        user = request.user
        
        # 基础查询：当前用户的通知
        queryset = Notification.objects.filter(user=user)
        
        # 筛选已读/未读
        is_read = request.query_params.get('is_read')
        if is_read is not None:
            if is_read.lower() == 'true':
                queryset = queryset.filter(is_read=True)
            elif is_read.lower() == 'false':
                queryset = queryset.filter(is_read=False)
        
        # 筛选通知类型
        notification_type = request.query_params.get('type')
        if notification_type:
            queryset = queryset.filter(notification_type=notification_type)
        
        # 分页
        paginator = PageNumberPagination()
        paginator.page_size = int(request.query_params.get('page_size', 20))
        page = paginator.paginate_queryset(queryset, request)
        
        if page is not None:
            serializer = NotificationListSerializer(page, many=True)
            return success_response(
                data={
                    'count': paginator.page.paginator.count,
                    'results': serializer.data,
                    'unread_count': Notification.objects.filter(
                        user=user, is_read=False
                    ).count()
                }
            )
        
        serializer = NotificationListSerializer(queryset, many=True)
        return success_response(
            data={
                'results': serializer.data,
                'unread_count': Notification.objects.filter(
                    user=user, is_read=False
                ).count()
            }
        )


class NotificationDetailView(APIView):
    """
    通知详情接口
    GET /api/notifications/<id>/ - 获取通知详情
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request, pk):
        """获取通知详情"""
        user = request.user
        
        try:
            notification = Notification.objects.get(pk=pk, user=user)
        except Notification.DoesNotExist:
            return error_response(
                code=ErrorCode.PARAM_ERROR,
                message='通知不存在',
                status_code=status.HTTP_404_NOT_FOUND
            )
        
        # 自动标记为已读
        if not notification.is_read:
            notification.mark_as_read()
        
        serializer = NotificationSerializer(notification)
        return success_response(data=serializer.data)


class NotificationMarkReadView(APIView):
    """
    标记通知已读接口
    POST /api/notifications/mark-read/ - 标记通知为已读
    
    请求体：
    - notification_ids: 要标记的通知ID列表（可选，不传则标记所有未读）
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        """标记通知为已读"""
        user = request.user
        
        serializer = MarkReadSerializer(data=request.data)
        if not serializer.is_valid():
            return error_response(
                code=ErrorCode.PARAM_ERROR,
                message='参数错误',
                data=serializer.errors
            )
        
        notification_ids = serializer.validated_data.get('notification_ids')
        
        # 构建查询
        queryset = Notification.objects.filter(user=user, is_read=False)
        
        if notification_ids:
            queryset = queryset.filter(id__in=notification_ids)
        
        # 批量更新
        now = timezone.now()
        updated_count = queryset.update(is_read=True, read_at=now)
        
        return success_response(
            data={
                'updated_count': updated_count,
                'unread_count': Notification.objects.filter(
                    user=user, is_read=False
                ).count()
            },
            message=f'已标记 {updated_count} 条通知为已读'
        )


class NotificationUnreadCountView(APIView):
    """
    未读通知数量接口
    GET /api/notifications/unread-count/ - 获取未读通知数量
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """获取未读通知数量"""
        user = request.user
        
        unread_count = Notification.objects.filter(
            user=user, is_read=False
        ).count()
        
        return success_response(
            data={'unread_count': unread_count}
        )
