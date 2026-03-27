"""
自定义异常处理
校园快递代取平台 - 异常处理模块
"""

from rest_framework.views import exception_handler
from rest_framework import status
from rest_framework.exceptions import (
    AuthenticationFailed, 
    NotAuthenticated,
    PermissionDenied,
    ValidationError,
)
from django.http import Http404
from django.core.exceptions import ObjectDoesNotExist

from .response import ErrorCode


def custom_exception_handler(exc, context):
    """
    自定义异常处理器
    将所有异常转换为统一的响应格式
    """
    # 先调用 DRF 默认的异常处理
    response = exception_handler(exc, context)
    
    if response is not None:
        # 构建统一响应格式
        custom_response_data = {
            'code': get_error_code(exc),
            'message': get_error_message(exc, response),
            'data': None
        }
        response.data = custom_response_data
    
    return response


def get_error_code(exc):
    """
    根据异常类型返回对应的错误码
    """
    if isinstance(exc, (AuthenticationFailed, NotAuthenticated)):
        return 401
    elif isinstance(exc, PermissionDenied):
        return 403
    elif isinstance(exc, (Http404, ObjectDoesNotExist)):
        return 404
    elif isinstance(exc, ValidationError):
        return ErrorCode.PARAM_ERROR
    else:
        return ErrorCode.SERVER_ERROR


def get_error_message(exc, response):
    """
    根据异常类型返回友好的错误消息
    """
    if isinstance(exc, (AuthenticationFailed, NotAuthenticated)):
        return '认证失败，请重新登录'
    elif isinstance(exc, PermissionDenied):
        # 使用权限类中定义的 message
        if hasattr(exc, 'detail'):
            return str(exc.detail)
        return '无权执行此操作'
    elif isinstance(exc, (Http404, ObjectDoesNotExist)):
        return '请求的资源不存在'
    elif isinstance(exc, ValidationError):
        # 处理验证错误，提取具体字段错误信息
        if isinstance(exc.detail, dict):
            errors = []
            for field, messages in exc.detail.items():
                if isinstance(messages, list):
                    errors.append(f"{field}: {messages[0]}")
                else:
                    errors.append(f"{field}: {messages}")
            return '; '.join(errors)
        elif isinstance(exc.detail, list):
            return exc.detail[0] if exc.detail else '参数验证失败'
        return str(exc.detail)
    else:
        return str(exc.detail) if hasattr(exc, 'detail') else '服务器内部错误'


class BusinessException(Exception):
    """
    业务异常基类
    用于抛出带有业务错误码的异常
    """
    def __init__(self, code, message=None):
        self.code = code
        self.message = message or get_error_message_by_code(code)
        super().__init__(self.message)


def get_error_message_by_code(code):
    """
    根据错误码获取默认错误消息
    """
    from .response import ERROR_MESSAGES
    return ERROR_MESSAGES.get(code, '未知错误')
