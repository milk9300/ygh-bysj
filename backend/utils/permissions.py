"""
自定义权限类
校园快递代取平台 - 权限控制模块
"""

from rest_framework import permissions


class IsRunner(permissions.BasePermission):
    """
    仅允许跑腿员访问
    用户角色: 0=普通用户, 1=跑腿员, 2=管理员
    """
    message = '仅跑腿员可执行此操作'

    def has_permission(self, request, view):
        return (
            request.user and 
            request.user.is_authenticated and 
            request.user.role >= 1
        )


class IsAdmin(permissions.BasePermission):
    """
    仅允许管理员访问
    """
    message = '仅管理员可执行此操作'

    def has_permission(self, request, view):
        return (
            request.user and 
            request.user.is_authenticated and 
            request.user.role == 2
        )


class IsOwnerOrAdmin(permissions.BasePermission):
    """
    仅允许对象所有者或管理员访问
    """
    message = '无权访问此资源'

    def has_object_permission(self, request, view, obj):
        if request.user.role == 2:
            return True
        # 检查对象是否有 user 属性
        if hasattr(obj, 'user'):
            return obj.user == request.user
        # 检查对象是否有 user_id 属性
        if hasattr(obj, 'user_id'):
            return obj.user_id == request.user.id
        return False


class IsProfileComplete(permissions.BasePermission):
    """
    检查用户信息是否完整
    用于限制信息不完整的用户发布订单
    """
    message = '请先完善个人信息（手机号和宿舍信息）'

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        # 检查手机号和宿舍信息是否完整
        return bool(user.phone and user.dormitory_id)


class AllowAny(permissions.AllowAny):
    """
    允许任何人访问（包括未认证用户）
    """
    pass
