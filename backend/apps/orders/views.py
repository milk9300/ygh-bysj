"""
订单视图
校园快递代取平台 - 订单模块视图
"""

from django.db import models, transaction
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated

from .models import Order
from .serializers import (
    OrderCreateSerializer,
    OrderListSerializer,
    OrderDetailSerializer,
    OrderHallSerializer,
    OrderAdminListSerializer,
    OrderAdminDetailSerializer,
)
from apps.wallet.models import Wallet
from utils.response import (
    success_response, 
    error_response, 
    created_response,
    ErrorCode,
    get_error_message,
)
from utils.permissions import IsProfileComplete, IsRunner
from utils.notifications import (
    notify_order_accepted,
    notify_order_picked,
    notify_order_delivered,
    notify_new_order,
    notify_order_cancelled,
    notify_cancel_request,
)
from rest_framework.views import APIView
from rest_framework.pagination import PageNumberPagination
from utils.permissions import IsAdmin
from utils.response import error_response as err_response


# 跑腿员最大进行中订单数量
MAX_RUNNER_IN_PROGRESS_ORDERS = 3


class OrderViewSet(viewsets.ModelViewSet):
    """
    订单视图集
    
    提供订单的 CRUD 操作和状态管理接口。
    """
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """
        根据用户角色返回不同的查询集
        - 普通用户：只能看到自己发布的订单
        - 跑腿员：可以看到自己发布的订单和自己接的订单
        - 管理员：可以看到所有订单
        """
        user = self.request.user
        
        if user.role == 2:  # 管理员
            return Order.objects.all()
        elif user.role == 1:  # 跑腿员
            return Order.objects.filter(
                models.Q(user=user) | models.Q(runner=user)
            ).distinct()
        else:  # 普通用户
            return Order.objects.filter(user=user)
    
    def get_serializer_class(self):
        """根据操作返回不同的序列化器"""
        if self.action == 'create':
            return OrderCreateSerializer
        elif self.action == 'list':
            return OrderListSerializer
        elif self.action == 'retrieve':
            return OrderDetailSerializer
        elif self.action == 'hall':
            return OrderHallSerializer
        return OrderDetailSerializer

    def create(self, request, *args, **kwargs):
        """
        创建订单
        
        流程：
        1. 验证用户信息完整性
        2. 验证请求数据
        3. 验证余额充足
        4. 扣款并创建订单
        5. 创建交易记录
        
        Requirements: 2.6, 2.7, 2.8
        """
        user = request.user
        
        # 1. 验证用户信息完整性 (Requirements: 1.4)
        if not user.is_profile_complete:
            return error_response(
                code=ErrorCode.USER_INFO_INCOMPLETE,
                message=get_error_message(ErrorCode.USER_INFO_INCOMPLETE)
            )
        
        # 2. 验证请求数据
        serializer = self.get_serializer(data=request.data)
        if not serializer.is_valid():
            # 提取第一个错误信息
            errors = serializer.errors
            first_error = None
            for field, messages in errors.items():
                if isinstance(messages, list) and messages:
                    first_error = f'{field}: {messages[0]}'
                else:
                    first_error = f'{field}: {messages}'
                break
            return error_response(
                code=ErrorCode.PARAM_ERROR,
                message=first_error or '参数错误'
            )
        
        # 获取计算后的价格
        price = serializer.validated_data['price']
        
        # 3. 验证余额充足 (Requirements: 2.7)
        try:
            wallet = Wallet.objects.get(user=user)
        except Wallet.DoesNotExist:
            # 如果钱包不存在，创建一个
            wallet = Wallet.objects.create(user=user)
        
        # 调试日志：打印余额信息
        print(f"[DEBUG] 用户 {user.id} 钱包信息:")
        print(f"  - balance: {wallet.balance} (类型: {type(wallet.balance)})")
        print(f"  - frozen: {wallet.frozen} (类型: {type(wallet.frozen)})")
        print(f"  - available_balance: {wallet.available_balance} (类型: {type(wallet.available_balance)})")
        print(f"  - 订单价格: {price} (类型: {type(price)})")
        print(f"  - 比较结果: {wallet.available_balance} < {price} = {wallet.available_balance < price}")
        
        if wallet.available_balance < price:
            return error_response(
                code=ErrorCode.BALANCE_INSUFFICIENT,
                message=get_error_message(ErrorCode.BALANCE_INSUFFICIENT)
            )
        
        # 4. 使用事务确保数据一致性
        try:
            with transaction.atomic():
                # 创建订单
                order = serializer.save()
                
                # 扣款并创建交易记录 (Requirements: 2.6, 2.8)
                wallet.pay(
                    amount=price,
                    order_id=order.id,
                    description=f'订单#{order.id}支付'
                )
        except ValueError as e:
            return error_response(
                code=ErrorCode.BALANCE_INSUFFICIENT,
                message=str(e)
            )
        except Exception as e:
            return error_response(
                code=ErrorCode.SERVER_ERROR,
                message=f'创建订单失败: {str(e)}'
            )
        
        # 返回创建成功的订单详情
        detail_serializer = OrderDetailSerializer(order)
        
        # 通知跑腿员有新订单 (Requirements: 10.5)
        try:
            notify_new_order(order)
        except Exception:
            # 通知发送失败不影响订单创建
            pass
        
        return created_response(
            data=detail_serializer.data,
            message='订单创建成功'
        )

    def list(self, request, *args, **kwargs):
        """
        获取订单列表
        
        支持按状态筛选：?status=0,1,2
        
        Requirements: 4.1
        """
        queryset = self.get_queryset()
        
        # 状态筛选
        status_param = request.query_params.get('status')
        if status_param:
            try:
                status_list = [int(s) for s in status_param.split(',')]
                queryset = queryset.filter(status__in=status_list)
            except ValueError:
                pass
        
        # 分页
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        return success_response(data=serializer.data)
    
    def retrieve(self, request, *args, **kwargs):
        """
        获取订单详情
        
        Requirements: 4.2
        """
        try:
            instance = self.get_object()
        except Exception:
            return error_response(
                code=ErrorCode.ORDER_NOT_FOUND,
                message=get_error_message(ErrorCode.ORDER_NOT_FOUND),
                status_code=status.HTTP_404_NOT_FOUND
            )
        
        serializer = self.get_serializer(instance)
        return success_response(data=serializer.data)
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated, IsRunner])
    def hall(self, request):
        """
        订单大厅 - 获取所有待接单订单
        
        仅跑腿员可访问，返回所有状态为"待接单"的订单。
        
        Requirements: 3.1
        """
        queryset = Order.objects.filter(status=Order.STATUS_PENDING)
        
        # 分页
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = OrderHallSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = OrderHallSerializer(queryset, many=True)
        return success_response(data=serializer.data)
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated, IsRunner])
    def runner(self, request):
        """
        跑腿员配送订单列表
        
        获取当前跑腿员负责配送的订单列表和统计信息。
        
        查询参数：
        - status: 订单状态筛选
        - stats: 是否返回统计信息（true/false）
        
        Requirements: 3.2
        """
        user = request.user
        
        # 获取跑腿员的配送订单
        queryset = Order.objects.filter(runner=user).select_related(
            'user', 'station', 'dormitory'
        ).order_by('-created_at')
        
        # 状态筛选
        status_filter = request.query_params.get('status')
        if status_filter is not None and status_filter != '':
            try:
                status_filter = int(status_filter)
                queryset = queryset.filter(status=status_filter)
            except ValueError:
                pass
        
        # 统计信息
        stats = None
        if request.query_params.get('stats', '').lower() == 'true':
            from django.db.models import Sum
            from datetime import date
            today = date.today()
            
            # 进行中订单数（已接单、已取件、已送达）
            in_progress = Order.objects.filter(
                runner=user,
                status__in=[Order.STATUS_ACCEPTED, Order.STATUS_PICKED, Order.STATUS_DELIVERED]
            ).count()
            
            # 今日完成订单数
            today_completed = Order.objects.filter(
                runner=user,
                status=Order.STATUS_COMPLETED,
                completed_at__date=today
            ).count()
            
            # 今日收入（已完成订单的佣金总和）
            today_income = Order.objects.filter(
                runner=user,
                status=Order.STATUS_COMPLETED,
                completed_at__date=today
            ).aggregate(total=Sum('commission'))['total'] or 0
            
            stats = {
                'in_progress': in_progress,
                'today_completed': today_completed,
                'today_income': str(today_income)
            }
        
        # 分页
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = OrderListSerializer(page, many=True)
            response_data = {
                'count': self.paginator.page.paginator.count,
                'results': serializer.data
            }
            if stats:
                response_data['stats'] = stats
            return success_response(data=response_data)
        
        serializer = OrderListSerializer(queryset, many=True)
        response_data = {'results': serializer.data}
        if stats:
            response_data['stats'] = stats
        return success_response(data=response_data)
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, IsRunner])
    def accept(self, request, pk=None):
        """
        接单接口
        
        跑腿员接取待接单状态的订单。
        
        验证：
        1. 验证跑腿员身份（通过 IsRunner 权限类）
        2. 验证订单状态为待接单
        3. 验证跑腿员进行中订单数量不超过限制
        4. 不能接自己发布的订单
        
        Requirements: 3.3, 3.7
        """
        user = request.user
        
        # 获取订单
        try:
            order = Order.objects.get(pk=pk)
        except Order.DoesNotExist:
            return error_response(
                code=ErrorCode.ORDER_NOT_FOUND,
                message=get_error_message(ErrorCode.ORDER_NOT_FOUND),
                status_code=status.HTTP_404_NOT_FOUND
            )
        
        # 验证订单状态为待接单
        if order.status != Order.STATUS_PENDING:
            return error_response(
                code=ErrorCode.ORDER_STATUS_INVALID,
                message='该订单已被接取或已取消'
            )
        
        # 不能接自己发布的订单
        if order.user_id == user.id:
            return error_response(
                code=ErrorCode.ORDER_NO_PERMISSION,
                message='不能接取自己发布的订单'
            )
        
        # 验证跑腿员进行中订单数量限制 (Requirements: 3.7)
        in_progress_count = Order.get_runner_in_progress_count(user.id)
        if in_progress_count >= MAX_RUNNER_IN_PROGRESS_ORDERS:
            return error_response(
                code=ErrorCode.ORDER_LIMIT_EXCEEDED,
                message=get_error_message(ErrorCode.ORDER_LIMIT_EXCEEDED)
            )
        
        # 使用事务更新订单状态
        with transaction.atomic():
            # 重新获取订单并加锁，防止并发接单
            order = Order.objects.select_for_update().get(pk=pk)
            
            # 再次验证状态（防止并发）
            if order.status != Order.STATUS_PENDING:
                return error_response(
                    code=ErrorCode.ORDER_STATUS_INVALID,
                    message='该订单已被其他跑腿员接取'
                )
            
            # 更新订单状态和绑定跑腿员
            order.status = Order.STATUS_ACCEPTED
            order.runner = user
            order.accepted_at = timezone.now()
            order.save(update_fields=['status', 'runner', 'accepted_at', 'updated_at'])
        
        # 通知用户订单已被接单 (Requirements: 10.1)
        try:
            notify_order_accepted(order)
        except Exception:
            # 通知发送失败不影响接单操作
            pass
        
        # 返回更新后的订单详情
        serializer = OrderDetailSerializer(order)
        return success_response(
            data=serializer.data,
            message='接单成功'
        )

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, IsRunner])
    def pickup(self, request, pk=None):
        """
        取件状态更新
        
        跑腿员到达快递站取件后，更新订单状态为"已取件"。
        
        验证：
        1. 订单存在
        2. 当前用户是该订单的跑腿员
        3. 订单状态为"已接单"
        
        Requirements: 3.4
        """
        user = request.user
        
        # 获取订单
        try:
            order = Order.objects.get(pk=pk)
        except Order.DoesNotExist:
            return error_response(
                code=ErrorCode.ORDER_NOT_FOUND,
                message=get_error_message(ErrorCode.ORDER_NOT_FOUND),
                status_code=status.HTTP_404_NOT_FOUND
            )
        
        # 验证当前用户是该订单的跑腿员
        if order.runner_id != user.id:
            return error_response(
                code=ErrorCode.ORDER_NO_PERMISSION,
                message='您不是该订单的跑腿员'
            )
        
        # 验证订单状态为已接单
        if order.status != Order.STATUS_ACCEPTED:
            return error_response(
                code=ErrorCode.ORDER_STATUS_INVALID,
                message='当前订单状态不允许此操作'
            )
        
        # 更新订单状态
        order.status = Order.STATUS_PICKED
        order.picked_at = timezone.now()
        order.save(update_fields=['status', 'picked_at', 'updated_at'])
        
        # 通知用户快递已取件 (Requirements: 10.2)
        try:
            notify_order_picked(order)
        except Exception:
            # 通知发送失败不影响状态更新
            pass
        
        serializer = OrderDetailSerializer(order)
        return success_response(
            data=serializer.data,
            message='已更新为取件状态'
        )
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, IsRunner])
    def deliver(self, request, pk=None):
        """
        送达状态更新
        
        跑腿员送达宿舍后，更新订单状态为"已送达"。
        
        验证：
        1. 订单存在
        2. 当前用户是该订单的跑腿员
        3. 订单状态为"已取件"
        
        Requirements: 3.5
        """
        user = request.user
        
        # 获取订单
        try:
            order = Order.objects.get(pk=pk)
        except Order.DoesNotExist:
            return error_response(
                code=ErrorCode.ORDER_NOT_FOUND,
                message=get_error_message(ErrorCode.ORDER_NOT_FOUND),
                status_code=status.HTTP_404_NOT_FOUND
            )
        
        # 验证当前用户是该订单的跑腿员
        if order.runner_id != user.id:
            return error_response(
                code=ErrorCode.ORDER_NO_PERMISSION,
                message='您不是该订单的跑腿员'
            )
        
        # 验证订单状态为已取件
        if order.status != Order.STATUS_PICKED:
            return error_response(
                code=ErrorCode.ORDER_STATUS_INVALID,
                message='当前订单状态不允许此操作'
            )
        
        # 更新订单状态
        order.status = Order.STATUS_DELIVERED
        order.delivered_at = timezone.now()
        order.save(update_fields=['status', 'delivered_at', 'updated_at'])
        
        # 通知用户快递已送达 (Requirements: 10.3)
        try:
            notify_order_delivered(order)
        except Exception:
            # 通知发送失败不影响状态更新
            pass
        
        serializer = OrderDetailSerializer(order)
        return success_response(
            data=serializer.data,
            message='已更新为送达状态'
        )
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def complete(self, request, pk=None):
        """
        完成订单
        
        用户确认收货后，订单状态更新为"已完成"，并结算跑腿员佣金。
        
        验证：
        1. 订单存在
        2. 当前用户是该订单的发单用户
        3. 订单状态为"已送达"
        
        Requirements: 3.6
        """
        user = request.user
        
        # 获取订单
        try:
            order = Order.objects.get(pk=pk)
        except Order.DoesNotExist:
            return error_response(
                code=ErrorCode.ORDER_NOT_FOUND,
                message=get_error_message(ErrorCode.ORDER_NOT_FOUND),
                status_code=status.HTTP_404_NOT_FOUND
            )
        
        # 验证当前用户是该订单的发单用户
        if order.user_id != user.id:
            return error_response(
                code=ErrorCode.ORDER_NO_PERMISSION,
                message='您不是该订单的发单用户'
            )
        
        # 验证订单状态为已送达
        if order.status != Order.STATUS_DELIVERED:
            return error_response(
                code=ErrorCode.ORDER_STATUS_INVALID,
                message='当前订单状态不允许此操作'
            )
        
        # 使用事务确保数据一致性
        with transaction.atomic():
            # 更新订单状态
            order.status = Order.STATUS_COMPLETED
            order.completed_at = timezone.now()
            order.save(update_fields=['status', 'completed_at', 'updated_at'])
            
            # 结算跑腿员佣金 (Requirements: 3.6)
            if order.runner:
                try:
                    runner_wallet = Wallet.objects.get(user=order.runner)
                except Wallet.DoesNotExist:
                    runner_wallet = Wallet.objects.create(user=order.runner)
                
                runner_wallet.receive_income(
                    amount=order.commission,
                    order_id=order.id,
                    description=f'订单#{order.id}佣金'
                )
        
        serializer = OrderDetailSerializer(order)
        return success_response(
            data=serializer.data,
            message='订单已完成，佣金已结算'
        )

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def cancel(self, request, pk=None):
        """
        取消订单（用户发起）
        
        - 待接单状态：直接取消并全额退款
        - 已接单状态：申请取消（需跑腿员同意）
        
        Requirements: 8.1, 8.2, 8.3
        """
        user = request.user
        
        # 获取订单
        try:
            order = Order.objects.get(pk=pk)
        except Order.DoesNotExist:
            return error_response(
                code=ErrorCode.ORDER_NOT_FOUND,
                message=get_error_message(ErrorCode.ORDER_NOT_FOUND),
                status_code=status.HTTP_404_NOT_FOUND
            )
        
        # 验证当前用户是该订单的发单用户
        if order.user_id != user.id:
            return error_response(
                code=ErrorCode.ORDER_NO_PERMISSION,
                message='您不是该订单的发单用户'
            )
        
        # 待接单状态：直接取消并退款 (Requirements: 8.1, 8.2)
        if order.status == Order.STATUS_PENDING:
            with transaction.atomic():
                # 更新订单状态
                order.status = Order.STATUS_CANCELLED
                order.cancelled_at = timezone.now()
                order.save(update_fields=['status', 'cancelled_at', 'updated_at'])
                
                # 全额退款
                try:
                    user_wallet = Wallet.objects.get(user=user)
                except Wallet.DoesNotExist:
                    user_wallet = Wallet.objects.create(user=user)
                
                user_wallet.refund(
                    amount=order.price,
                    order_id=order.id,
                    description=f'订单#{order.id}取消退款'
                )
            
            # 通知用户订单已取消（仅通知用户，无跑腿员）
            try:
                notify_order_cancelled(order, notify_user=True, notify_runner=False)
            except Exception:
                pass
            
            serializer = OrderDetailSerializer(order)
            return success_response(
                data=serializer.data,
                message='订单已取消，费用已退还'
            )
        
        # 已接单状态：申请取消 (Requirements: 8.3)
        elif order.status == Order.STATUS_ACCEPTED:
            order.status = Order.STATUS_CANCEL_PENDING
            order.save(update_fields=['status', 'updated_at'])
            
            # 通知跑腿员用户申请取消
            try:
                notify_cancel_request(order)
            except Exception:
                pass
            
            serializer = OrderDetailSerializer(order)
            return success_response(
                data=serializer.data,
                message='已提交取消申请，等待跑腿员确认'
            )
        
        # 其他状态不允许取消
        else:
            return error_response(
                code=ErrorCode.ORDER_STATUS_INVALID,
                message='当前订单状态不允许取消'
            )
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, IsRunner])
    def approve_cancel(self, request, pk=None):
        """
        跑腿员同意取消订单
        
        当用户申请取消已接单的订单时，跑腿员可以同意取消。
        同意后订单状态变为已取消，并退还用户费用。
        
        Requirements: 8.4
        """
        user = request.user
        
        # 获取订单
        try:
            order = Order.objects.get(pk=pk)
        except Order.DoesNotExist:
            return error_response(
                code=ErrorCode.ORDER_NOT_FOUND,
                message=get_error_message(ErrorCode.ORDER_NOT_FOUND),
                status_code=status.HTTP_404_NOT_FOUND
            )
        
        # 验证当前用户是该订单的跑腿员
        if order.runner_id != user.id:
            return error_response(
                code=ErrorCode.ORDER_NO_PERMISSION,
                message='您不是该订单的跑腿员'
            )
        
        # 验证订单状态为申请取消中
        if order.status != Order.STATUS_CANCEL_PENDING:
            return error_response(
                code=ErrorCode.ORDER_STATUS_INVALID,
                message='当前订单状态不允许此操作'
            )
        
        with transaction.atomic():
            # 更新订单状态
            order.status = Order.STATUS_CANCELLED
            order.cancelled_at = timezone.now()
            order.runner = None  # 释放跑腿员绑定
            order.save(update_fields=['status', 'cancelled_at', 'runner', 'updated_at'])
            
            # 退还用户费用
            try:
                user_wallet = Wallet.objects.get(user=order.user)
            except Wallet.DoesNotExist:
                user_wallet = Wallet.objects.create(user=order.user)
            
            user_wallet.refund(
                amount=order.price,
                order_id=order.id,
                description=f'订单#{order.id}取消退款'
            )
        
        # 通知用户订单已取消
        try:
            notify_order_cancelled(order, notify_user=True, notify_runner=False)
        except Exception:
            pass
        
        serializer = OrderDetailSerializer(order)
        return success_response(
            data=serializer.data,
            message='已同意取消，费用已退还用户'
        )
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, IsRunner])
    def reject_cancel(self, request, pk=None):
        """
        跑腿员拒绝取消订单
        
        当用户申请取消已接单的订单时，跑腿员可以拒绝取消。
        拒绝后订单状态恢复为已接单，继续配送。
        
        Requirements: 8.5
        """
        user = request.user
        
        # 获取订单
        try:
            order = Order.objects.get(pk=pk)
        except Order.DoesNotExist:
            return error_response(
                code=ErrorCode.ORDER_NOT_FOUND,
                message=get_error_message(ErrorCode.ORDER_NOT_FOUND),
                status_code=status.HTTP_404_NOT_FOUND
            )
        
        # 验证当前用户是该订单的跑腿员
        if order.runner_id != user.id:
            return error_response(
                code=ErrorCode.ORDER_NO_PERMISSION,
                message='您不是该订单的跑腿员'
            )
        
        # 验证订单状态为申请取消中
        if order.status != Order.STATUS_CANCEL_PENDING:
            return error_response(
                code=ErrorCode.ORDER_STATUS_INVALID,
                message='当前订单状态不允许此操作'
            )
        
        # 恢复订单状态为已接单
        order.status = Order.STATUS_ACCEPTED
        order.save(update_fields=['status', 'updated_at'])
        
        serializer = OrderDetailSerializer(order)
        return success_response(
            data=serializer.data,
            message='已拒绝取消申请，订单继续配送'
        )


# ==================== 管理员订单管理模块 ====================

class AdminOrderListView(APIView):
    """
    订单管理列表接口（管理员）
    GET /api/orders/admin/orders/ - 获取订单列表
    
    支持查询参数：
    - status: 状态筛选（0-6）
    - search: 搜索关键词（订单ID、取件码、收件人）
    - start_date: 开始日期（YYYY-MM-DD）
    - end_date: 结束日期（YYYY-MM-DD）
    - page: 页码
    - page_size: 每页数量
    
    Requirements: 7.3
    """
    permission_classes = [IsAuthenticated, IsAdmin]
    
    def get(self, request):
        """获取订单列表"""
        from django.db.models import Q
        
        queryset = Order.objects.select_related(
            'user', 'runner', 'station', 'dormitory'
        ).all()
        
        # 状态筛选
        status_param = request.query_params.get('status')
        if status_param is not None and status_param != '':
            try:
                status_list = [int(s) for s in status_param.split(',')]
                queryset = queryset.filter(status__in=status_list)
            except ValueError:
                pass
        
        # 搜索筛选
        search = request.query_params.get('search', '').strip()
        if search:
            # 尝试按订单ID搜索
            try:
                order_id = int(search)
                queryset = queryset.filter(id=order_id)
            except ValueError:
                # 按取件码或收件人搜索
                queryset = queryset.filter(
                    Q(pickup_code__icontains=search) |
                    Q(receiver_name__icontains=search)
                )
        
        # 日期范围筛选
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')
        
        if start_date:
            try:
                from datetime import datetime
                start = datetime.strptime(start_date, '%Y-%m-%d')
                queryset = queryset.filter(created_at__date__gte=start.date())
            except ValueError:
                pass
        
        if end_date:
            try:
                from datetime import datetime
                end = datetime.strptime(end_date, '%Y-%m-%d')
                queryset = queryset.filter(created_at__date__lte=end.date())
            except ValueError:
                pass
        
        # 排序
        queryset = queryset.order_by('-created_at')
        
        # 分页
        paginator = PageNumberPagination()
        paginator.page_size = int(request.query_params.get('page_size', 10))
        page = paginator.paginate_queryset(queryset, request)
        
        serializer = OrderAdminListSerializer(page, many=True)
        
        return success_response(data={
            'count': paginator.page.paginator.count,
            'results': serializer.data
        })


class AdminOrderDetailView(APIView):
    """
    订单管理详情接口（管理员）
    GET /api/orders/admin/orders/<id>/ - 获取订单详情
    
    Requirements: 7.3
    """
    permission_classes = [IsAuthenticated, IsAdmin]
    
    def get(self, request, pk):
        """获取订单详情"""
        try:
            order = Order.objects.select_related(
                'user', 'runner', 'station', 'dormitory'
            ).get(pk=pk)
        except Order.DoesNotExist:
            return error_response(
                code=ErrorCode.ORDER_NOT_FOUND,
                message=get_error_message(ErrorCode.ORDER_NOT_FOUND),
                status_code=status.HTTP_404_NOT_FOUND
            )
        
        serializer = OrderAdminDetailSerializer(order)
        return success_response(data=serializer.data)


class AdminOrderTrendView(APIView):
    """
    订单趋势统计接口（管理员）
    GET /api/orders/admin/trend/ - 获取订单趋势数据
    
    支持查询参数：
    - days: 统计天数（默认7天）
    
    Requirements: 7.1
    """
    permission_classes = [IsAuthenticated, IsAdmin]
    
    def get(self, request):
        """获取订单趋势数据"""
        from datetime import date, timedelta
        from django.db.models import Count, Sum
        from django.db.models.functions import TruncDate
        
        # 获取统计天数
        days = int(request.query_params.get('days', 7))
        if days < 1:
            days = 7
        if days > 30:
            days = 30
        
        # 计算日期范围
        end_date = date.today()
        start_date = end_date - timedelta(days=days - 1)
        
        # 按日期统计订单数量
        order_stats = Order.objects.filter(
            created_at__date__gte=start_date,
            created_at__date__lte=end_date
        ).annotate(
            date=TruncDate('created_at')
        ).values('date').annotate(
            count=Count('id'),
            income=Sum('price')
        ).order_by('date')
        
        # 按日期统计完成订单数量
        completed_stats = Order.objects.filter(
            status=Order.STATUS_COMPLETED,
            completed_at__date__gte=start_date,
            completed_at__date__lte=end_date
        ).annotate(
            date=TruncDate('completed_at')
        ).values('date').annotate(
            count=Count('id')
        ).order_by('date')
        
        # 构建日期列表和数据映射
        date_list = []
        order_count_map = {str(item['date']): item['count'] for item in order_stats}
        income_map = {str(item['date']): float(item['income'] or 0) for item in order_stats}
        completed_map = {str(item['date']): item['count'] for item in completed_stats}
        
        current_date = start_date
        dates = []
        order_counts = []
        completed_counts = []
        incomes = []
        
        while current_date <= end_date:
            date_str = str(current_date)
            dates.append(current_date.strftime('%m-%d'))
            order_counts.append(order_count_map.get(date_str, 0))
            completed_counts.append(completed_map.get(date_str, 0))
            incomes.append(income_map.get(date_str, 0))
            current_date += timedelta(days=1)
        
        return success_response(data={
            'dates': dates,
            'order_counts': order_counts,
            'completed_counts': completed_counts,
            'incomes': incomes
        })
