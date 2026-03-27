"""
钱包序列化器
"""

from rest_framework import serializers
from decimal import Decimal
from .models import Wallet, Transaction


class WalletSerializer(serializers.ModelSerializer):
    """钱包序列化器"""
    available_balance = serializers.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        read_only=True
    )
    
    class Meta:
        model = Wallet
        fields = ['id', 'balance', 'frozen', 'available_balance', 'created_at', 'updated_at']
        read_only_fields = ['id', 'balance', 'frozen', 'created_at', 'updated_at']


class TransactionSerializer(serializers.ModelSerializer):
    """交易记录序列化器"""
    type_display = serializers.CharField(source='get_type_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = Transaction
        fields = [
            'id', 'type', 'type_display', 'amount', 'balance_after',
            'description', 'related_order_id', 'status', 'status_display', 'created_at'
        ]
        read_only_fields = fields


class RechargeSerializer(serializers.Serializer):
    """充值请求序列化器"""
    amount = serializers.DecimalField(
        max_digits=10, 
        decimal_places=2,
        min_value=Decimal('0.01'),
        max_value=Decimal('10000.00'),
        help_text='充值金额，范围 0.01 - 10000.00'
    )
    
    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError('充值金额必须大于0')
        return value


class WithdrawSerializer(serializers.Serializer):
    """提现请求序列化器"""
    amount = serializers.DecimalField(
        max_digits=10, 
        decimal_places=2,
        min_value=Decimal('1.00'),
        max_value=Decimal('5000.00'),
        help_text='提现金额，范围 1.00 - 5000.00'
    )
    
    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError('提现金额必须大于0')
        return value
