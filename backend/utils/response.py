"""
统一响应格式
校园快递代取平台 - API 响应封装模块
"""

from rest_framework.response import Response
from rest_framework import status


class APIResponse(Response):
    """
    统一 API 响应格式
    
    成功响应格式:
    {
        "code": 0,
        "message": "success",
        "data": {...}
    }
    
    错误响应格式:
    {
        "code": 1001,
        "message": "错误描述",
        "data": null
    }
    """
    
    def __init__(self, data=None, code=0, message='success', 
                 status_code=status.HTTP_200_OK, **kwargs):
        response_data = {
            'code': code,
            'message': message,
            'data': data
        }
        super().__init__(data=response_data, status=status_code, **kwargs)


def success_response(data=None, message='success'):
    """
    成功响应快捷方法
    """
    return APIResponse(data=data, code=0, message=message)


def error_response(code, message, data=None, status_code=status.HTTP_400_BAD_REQUEST):
    """
    错误响应快捷方法
    """
    return APIResponse(data=data, code=code, message=message, status_code=status_code)


def created_response(data=None, message='创建成功'):
    """
    创建成功响应
    """
    return APIResponse(data=data, code=0, message=message, 
                       status_code=status.HTTP_201_CREATED)


def deleted_response(message='删除成功'):
    """
    删除成功响应
    """
    return APIResponse(data=None, code=0, message=message,
                       status_code=status.HTTP_200_OK)


# 业务错误码定义
class ErrorCode:
    """
    业务错误码常量
    """
    # 用户相关 1001-1099
    USER_INFO_INCOMPLETE = 1001
    BALANCE_INSUFFICIENT = 1002
    
    # 订单相关 1101-1199
    ORDER_NOT_FOUND = 1003
    ORDER_NO_PERMISSION = 1004
    ORDER_STATUS_INVALID = 1005
    ORDER_LIMIT_EXCEEDED = 1006
    
    # 跑腿员相关 1201-1299
    RUNNER_APPLICATION_EXISTS = 1007
    
    # 评价相关 1301-1399
    RATING_OUT_OF_RANGE = 1008
    
    # 通用错误 9001-9999
    PARAM_ERROR = 9001
    SERVER_ERROR = 9999


# 错误码对应的默认消息
ERROR_MESSAGES = {
    ErrorCode.USER_INFO_INCOMPLETE: '用户信息不完整，请先完善手机号和宿舍信息',
    ErrorCode.BALANCE_INSUFFICIENT: '余额不足，请先充值',
    ErrorCode.ORDER_NOT_FOUND: '订单不存在',
    ErrorCode.ORDER_NO_PERMISSION: '无权操作此订单',
    ErrorCode.ORDER_STATUS_INVALID: '当前订单状态不允许此操作',
    ErrorCode.ORDER_LIMIT_EXCEEDED: '接单数量已达上限（最多3个进行中订单）',
    ErrorCode.RUNNER_APPLICATION_EXISTS: '您已提交过跑腿员申请，请等待审核',
    ErrorCode.RATING_OUT_OF_RANGE: '评分必须在1-5之间',
    ErrorCode.PARAM_ERROR: '参数错误',
    ErrorCode.SERVER_ERROR: '服务器内部错误',
}


def get_error_message(code):
    """
    根据错误码获取默认错误消息
    """
    return ERROR_MESSAGES.get(code, '未知错误')
