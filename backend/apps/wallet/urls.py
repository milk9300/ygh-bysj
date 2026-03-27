"""
钱包模块 URL 配置
"""

from django.urls import path
from .views import (
    WalletBalanceView,
    RechargeView,
    WithdrawView,
    TransactionListView,
    IncomeStatsView
)

urlpatterns = [
    path('balance/', WalletBalanceView.as_view(), name='wallet-balance'),
    path('recharge/', RechargeView.as_view(), name='wallet-recharge'),
    path('withdraw/', WithdrawView.as_view(), name='wallet-withdraw'),
    path('transactions/', TransactionListView.as_view(), name='wallet-transactions'),
    path('income-stats/', IncomeStatsView.as_view(), name='wallet-income-stats'),
]
