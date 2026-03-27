"""
钱包视图
提供余额查询、充值、提现、交易记录等接口
"""

from rest_framework import status
from rest_framework.views import APIView
from rest_framework.generics import ListAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db import transaction

from .models import Wallet, Transaction
from .serializers import (
    WalletSerializer, 
    TransactionSerializer,
    RechargeSerializer,
    WithdrawSerializer
)
from utils.response import APIResponse, success_response, error_response


def get_or_create_wallet(user):
    """获取或创建用户钱包"""
    wallet, created = Wallet.objects.get_or_create(user=user)
    return wallet


class WalletBalanceView(APIView):
    """
    获取钱包余额
    GET /api/wallet/balance/
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        wallet = get_or_create_wallet(request.user)
        serializer = WalletSerializer(wallet)
        return success_response(data=serializer.data, message='获取余额成功')


class RechargeView(APIView):
    """
    充值接口（模拟充值，无真实支付）
    POST /api/wallet/recharge/
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        serializer = RechargeSerializer(data=request.data)
        if not serializer.is_valid():
            return error_response(
                code=400, 
                message='参数错误', 
                data=serializer.errors
            )
        
        amount = serializer.validated_data['amount']
        
        with transaction.atomic():
            wallet = get_or_create_wallet(request.user)
            trans = wallet.recharge(amount, description=f'模拟充值 {amount} 元')
        
        return success_response(
            data={
                'balance': str(wallet.balance),
                'transaction_id': trans.id
            },
            message=f'充值成功，当前余额 {wallet.balance} 元'
        )


class WithdrawView(APIView):
    """
    提现申请接口（模拟提现，无真实转账）
    POST /api/wallet/withdraw/
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        serializer = WithdrawSerializer(data=request.data)
        if not serializer.is_valid():
            return error_response(
                code=400, 
                message='参数错误', 
                data=serializer.errors
            )
        
        amount = serializer.validated_data['amount']
        
        try:
            with transaction.atomic():
                wallet = get_or_create_wallet(request.user)
                trans = wallet.request_withdraw(amount, description=f'提现申请 {amount} 元')
                # 模拟提现：直接完成提现操作
                wallet.complete_withdraw(trans)
        except ValueError as e:
            return error_response(
                code=400, 
                message=str(e)
            )
        
        return success_response(
            data={
                'balance': str(wallet.balance),
                'transaction_id': trans.id
            },
            message=f'提现成功，当前余额 {wallet.balance} 元'
        )


class TransactionListView(ListAPIView):
    """
    交易记录列表
    GET /api/wallet/transactions/
    支持按类型筛选：?type=recharge|payment|income|refund|withdraw
    """
    permission_classes = [IsAuthenticated]
    serializer_class = TransactionSerializer
    
    def get_queryset(self):
        wallet = get_or_create_wallet(self.request.user)
        queryset = Transaction.objects.filter(wallet=wallet)
        
        # 按类型筛选
        trans_type = self.request.query_params.get('type')
        if trans_type and trans_type in dict(Transaction.TYPE_CHOICES):
            queryset = queryset.filter(type=trans_type)
        
        return queryset.order_by('-created_at')
    
    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        page = self.paginate_queryset(queryset)
        
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            # 返回统一格式的分页响应
            return success_response(
                data={
                    'results': serializer.data,
                    'count': self.paginator.page.paginator.count,
                    'next': self.paginator.get_next_link(),
                    'previous': self.paginator.get_previous_link()
                },
                message='获取交易记录成功'
            )
        
        serializer = self.get_serializer(queryset, many=True)
        return success_response(data={'results': serializer.data}, message='获取交易记录成功')


class IncomeStatsView(APIView):
    """
    收入统计（跑腿员专用）
    GET /api/wallet/income-stats/
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        wallet = get_or_create_wallet(request.user)
        
        # 统计总收入
        income_transactions = Transaction.objects.filter(
            wallet=wallet,
            type=Transaction.TYPE_INCOME
        )
        
        total_income = sum(t.amount for t in income_transactions)
        income_count = income_transactions.count()
        
        return success_response(
            data={
                'total_income': str(total_income),
                'income_count': income_count,
                'balance': str(wallet.balance),
                'available_balance': str(wallet.available_balance)
            },
            message='获取收入统计成功'
        )
