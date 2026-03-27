"""
地点视图
校园快递代取平台 - 地点管理模块
"""

from decimal import Decimal
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated, AllowAny

from .models import ExpressStation, Dormitory, PriceRule
from .serializers import (
    ExpressStationSerializer, ExpressStationListSerializer,
    DormitorySerializer, DormitoryListSerializer,
    PriceRuleSerializer, CalculatePriceSerializer, CalculatePriceResponseSerializer
)
from utils.permissions import IsAdmin
from utils.response import success_response, error_response, created_response, deleted_response, ErrorCode
from utils.pricing import (
    get_price_by_package_type, 
    calculate_commission,
    PACKAGE_SMALL,
    PACKAGE_LARGE,
    PACKAGE_URGENT,
    PRICE_SMALL,
    PRICE_LARGE,
)


class ExpressStationViewSet(viewsets.ModelViewSet):
    """
    快递站点视图集
    
    提供快递站点的 CRUD 操作：
    - list: 获取站点列表（普通用户只能看到启用的站点）
    - retrieve: 获取站点详情
    - create: 创建站点（仅管理员）
    - update: 更新站点（仅管理员）
    - destroy: 删除站点（仅管理员）
    """
    queryset = ExpressStation.objects.all()
    serializer_class = ExpressStationSerializer
    
    def get_permissions(self):
        """
        根据操作类型设置权限：
        - list/retrieve: 允许所有已认证用户
        - create/update/destroy: 仅管理员
        """
        if self.action in ['list', 'retrieve']:
            return [AllowAny()]
        return [IsAdmin()]
    
    def get_queryset(self):
        """
        根据用户角色过滤查询集：
        - 管理员可以看到所有站点
        - 普通用户只能看到启用的站点
        """
        queryset = ExpressStation.objects.all()
        user = self.request.user
        
        # 未认证用户或非管理员只能看到启用的站点
        if not user.is_authenticated or user.role != 2:
            queryset = queryset.filter(is_active=True)
        
        return queryset.order_by('name')
    
    def get_serializer_class(self):
        """
        根据操作类型选择序列化器
        """
        if self.action == 'list' and (
            not self.request.user.is_authenticated or 
            self.request.user.role != 2
        ):
            return ExpressStationListSerializer
        return ExpressStationSerializer
    
    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return success_response(data=serializer.data)
    
    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return success_response(data=serializer.data)
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if not serializer.is_valid():
            return error_response(
                code=ErrorCode.PARAM_ERROR,
                message='参数错误',
                data=serializer.errors
            )
        serializer.save()
        return created_response(data=serializer.data, message='快递站点创建成功')
    
    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        if not serializer.is_valid():
            return error_response(
                code=ErrorCode.PARAM_ERROR,
                message='参数错误',
                data=serializer.errors
            )
        serializer.save()
        return success_response(data=serializer.data, message='快递站点更新成功')
    
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.delete()
        return deleted_response(message='快递站点删除成功')


class DormitoryViewSet(viewsets.ModelViewSet):
    """
    宿舍楼视图集
    
    提供宿舍楼的 CRUD 操作：
    - list: 获取宿舍楼列表（普通用户只能看到启用的宿舍楼）
    - retrieve: 获取宿舍楼详情
    - create: 创建宿舍楼（仅管理员）
    - update: 更新宿舍楼（仅管理员）
    - destroy: 删除宿舍楼（仅管理员）
    """
    queryset = Dormitory.objects.all()
    serializer_class = DormitorySerializer
    
    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            return [AllowAny()]
        return [IsAdmin()]
    
    def get_queryset(self):
        queryset = Dormitory.objects.all()
        user = self.request.user
        
        if not user.is_authenticated or user.role != 2:
            queryset = queryset.filter(is_active=True)
        
        return queryset.order_by('area', 'name')
    
    def get_serializer_class(self):
        if self.action == 'list' and (
            not self.request.user.is_authenticated or 
            self.request.user.role != 2
        ):
            return DormitoryListSerializer
        return DormitorySerializer
    
    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return success_response(data=serializer.data)
    
    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return success_response(data=serializer.data)
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if not serializer.is_valid():
            return error_response(
                code=ErrorCode.PARAM_ERROR,
                message='参数错误',
                data=serializer.errors
            )
        serializer.save()
        return created_response(data=serializer.data, message='宿舍楼创建成功')
    
    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        if not serializer.is_valid():
            return error_response(
                code=ErrorCode.PARAM_ERROR,
                message='参数错误',
                data=serializer.errors
            )
        serializer.save()
        return success_response(data=serializer.data, message='宿舍楼更新成功')
    
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.delete()
        return deleted_response(message='宿舍楼删除成功')


class PriceRuleViewSet(viewsets.ModelViewSet):
    """
    价格规则视图集
    
    提供价格规则的 CRUD 操作（仅管理员）：
    - list: 获取所有价格规则
    - retrieve: 获取规则详情
    - create: 创建规则
    - update: 更新规则
    - destroy: 删除规则
    - active: 获取当前激活的规则
    """
    queryset = PriceRule.objects.all()
    serializer_class = PriceRuleSerializer
    permission_classes = [IsAdmin]
    
    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset().order_by('-is_active', '-created_at')
        serializer = self.get_serializer(queryset, many=True)
        return success_response(data=serializer.data)
    
    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return success_response(data=serializer.data)
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if not serializer.is_valid():
            return error_response(
                code=ErrorCode.PARAM_ERROR,
                message='参数错误',
                data=serializer.errors
            )
        serializer.save()
        return created_response(data=serializer.data, message='价格规则创建成功')
    
    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        if not serializer.is_valid():
            return error_response(
                code=ErrorCode.PARAM_ERROR,
                message='参数错误',
                data=serializer.errors
            )
        serializer.save()
        return success_response(data=serializer.data, message='价格规则更新成功')
    
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.is_active:
            return error_response(
                code=ErrorCode.PARAM_ERROR,
                message='不能删除当前激活的价格规则'
            )
        instance.delete()
        return deleted_response(message='价格规则删除成功')
    
    @action(detail=False, methods=['get'], permission_classes=[AllowAny])
    def active(self, request):
        """获取当前激活的价格规则"""
        rule = PriceRule.get_active_rule()
        if not rule:
            return error_response(
                code=ErrorCode.PARAM_ERROR,
                message='暂无激活的价格规则'
            )
        serializer = self.get_serializer(rule)
        return success_response(data=serializer.data)


class CalculatePriceView:
    """
    价格计算视图（已废弃，使用 calculate_price_view 函数视图）
    """
    pass


# 函数视图：计算价格
from rest_framework.decorators import api_view, permission_classes as perm_classes

@api_view(['POST'])
@perm_classes([AllowAny])
def calculate_price_view(request):
    """
    计算配送价格接口
    
    POST /api/locations/calculate-price/
    
    请求体:
    {
        "package_type": "small",  // small=小件, large=大件, urgent=紧急订单
        "custom_price": 5.00      // 仅紧急订单需要
    }
    
    响应:
    {
        "code": 0,
        "message": "success",
        "data": {
            "package_type": "small",
            "package_type_display": "小件",
            "price": "1.00",
            "commission": "0.80"
        }
    }
    """
    package_type = request.data.get('package_type', PACKAGE_SMALL)
    custom_price = request.data.get('custom_price')
    
    # 验证包裹类型
    valid_types = [PACKAGE_SMALL, PACKAGE_LARGE, PACKAGE_URGENT]
    if package_type not in valid_types:
        return error_response(
            code=ErrorCode.PARAM_ERROR,
            message=f'无效的包裹类型，可选值: {", ".join(valid_types)}'
        )
    
    # 计算价格
    try:
        price = get_price_by_package_type(package_type, custom_price)
    except ValueError as e:
        return error_response(
            code=ErrorCode.PARAM_ERROR,
            message=str(e)
        )
    
    # 计算佣金
    commission = calculate_commission(price)
    
    # 包裹类型显示文本
    type_display_map = {
        PACKAGE_SMALL: '小件',
        PACKAGE_LARGE: '大件',
        PACKAGE_URGENT: '紧急订单',
    }
    
    response_data = {
        'package_type': package_type,
        'package_type_display': type_display_map.get(package_type, '未知'),
        'price': str(price),
        'commission': str(commission)
    }
    
    return success_response(data=response_data)
