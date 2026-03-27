<template>
  <view class="container">
    <!-- 余额卡片 -->
    <view class="balance-card">
      <view class="balance-header">
        <text class="balance-label">账户余额（元）</text>
        <view class="balance-eye" @click="toggleBalanceVisible">
          <text class="iconfont">{{ balanceVisible ? '👁' : '👁‍🗨' }}</text>
        </view>
      </view>
      <view class="balance-amount">
        <text class="amount">{{ balanceVisible ? formatMoney(walletInfo.balance) : '****' }}</text>
      </view>
      <view class="balance-info" v-if="walletInfo.frozen > 0">
        <text class="frozen-label">冻结金额：</text>
        <text class="frozen-amount">¥{{ formatMoney(walletInfo.frozen) }}</text>
      </view>
      <view class="balance-actions">
        <view class="action-btn recharge-btn" @click="goToRecharge">
          <text class="btn-text">充值</text>
        </view>
        <view class="action-btn withdraw-btn" @click="goToWithdraw" v-if="isRunner">
          <text class="btn-text">提现</text>
        </view>
      </view>
    </view>

    <!-- 跑腿员收入统计 -->
    <view class="income-card" v-if="isRunner">
      <view class="card-title">收入统计</view>
      <view class="income-stats">
        <view class="stat-item">
          <text class="stat-value">¥{{ formatMoney(incomeStats.total_income) }}</text>
          <text class="stat-label">累计收入</text>
        </view>
        <view class="stat-divider"></view>
        <view class="stat-item">
          <text class="stat-value">{{ incomeStats.income_count }}</text>
          <text class="stat-label">完成订单</text>
        </view>
        <view class="stat-divider"></view>
        <view class="stat-item">
          <text class="stat-value">¥{{ formatMoney(incomeStats.available_balance) }}</text>
          <text class="stat-label">可提现</text>
        </view>
      </view>
    </view>

    <!-- 功能入口 -->
    <view class="menu-card">
      <view class="menu-item" @click="goToTransactions">
        <view class="menu-icon">📋</view>
        <text class="menu-text">交易记录</text>
        <text class="menu-arrow">›</text>
      </view>
      <view class="menu-item" @click="goToRecharge">
        <view class="menu-icon">💰</view>
        <text class="menu-text">充值</text>
        <text class="menu-arrow">›</text>
      </view>
      <view class="menu-item" @click="goToWithdraw" v-if="isRunner">
        <view class="menu-icon">💳</view>
        <text class="menu-text">提现</text>
        <text class="menu-arrow">›</text>
      </view>
    </view>

    <!-- 最近交易 -->
    <view class="recent-card">
      <view class="card-header">
        <text class="card-title">最近交易</text>
        <text class="card-more" @click="goToTransactions">查看全部 ›</text>
      </view>
      <view class="transaction-list" v-if="recentTransactions.length > 0">
        <view 
          class="transaction-item" 
          v-for="item in recentTransactions" 
          :key="item.id"
        >
          <view class="trans-left">
            <text class="trans-type" :style="{ color: getTransactionColor(item.type) }">
              {{ item.type_display }}
            </text>
            <text class="trans-desc">{{ item.description }}</text>
            <text class="trans-time">{{ formatDateTime(item.created_at) }}</text>
          </view>
          <view class="trans-right">
            <text 
              class="trans-amount" 
              :class="{ 'amount-positive': item.amount > 0, 'amount-negative': item.amount < 0 }"
            >
              {{ item.amount > 0 ? '+' : '' }}{{ formatMoney(item.amount) }}
            </text>
          </view>
        </view>
      </view>
      <view class="empty-list" v-else>
        <text class="empty-text">暂无交易记录</text>
      </view>
    </view>
  </view>
</template>

<script>
import walletApi from '@/api/wallet'
import { formatMoney, formatDateTime, getTransactionType } from '@/utils/index'

export default {
  data() {
    return {
      balanceVisible: true,
      walletInfo: {
        balance: '0.00',
        frozen: '0.00',
        available_balance: '0.00'
      },
      incomeStats: {
        total_income: '0.00',
        income_count: 0,
        available_balance: '0.00'
      },
      recentTransactions: [],
      userInfo: null
    }
  },
  computed: {
    isRunner() {
      return this.userInfo && this.userInfo.role === 1
    }
  },
  onShow() {
    this.loadUserInfo()
    this.loadWalletInfo()
    this.loadRecentTransactions()
  },
  methods: {
    formatMoney,
    formatDateTime,
    
    loadUserInfo() {
      const userInfo = uni.getStorageSync('userInfo')
      if (userInfo) {
        this.userInfo = userInfo
        if (this.isRunner) {
          this.loadIncomeStats()
        }
      }
    },
    
    async loadWalletInfo() {
      try {
        const res = await walletApi.getBalance()
        // 后端返回格式: { code: 0, data: {...} }
        if (res.code === 0 && res.data) {
          this.walletInfo = res.data
        }
      } catch (e) {
        console.error('获取余额失败:', e)
      }
    },
    
    async loadIncomeStats() {
      try {
        const res = await walletApi.getIncomeStats()
        // 后端返回格式: { code: 0, data: {...} }
        if (res.code === 0 && res.data) {
          this.incomeStats = res.data
        }
      } catch (e) {
        console.error('获取收入统计失败:', e)
      }
    },
    
    async loadRecentTransactions() {
      try {
        const res = await walletApi.getTransactions({ page_size: 5 })
        // 后端返回格式: { code: 0, data: { results: [...] } }
        if (res.code === 0 && res.data) {
          this.recentTransactions = res.data.results || []
        }
      } catch (e) {
        console.error('获取交易记录失败:', e)
      }
    },
    
    toggleBalanceVisible() {
      this.balanceVisible = !this.balanceVisible
    },
    
    getTransactionColor(type) {
      const typeInfo = getTransactionType(type)
      return typeInfo.color
    },
    
    goToRecharge() {
      uni.navigateTo({
        url: '/pages/wallet/recharge/recharge'
      })
    },
    
    goToWithdraw() {
      uni.navigateTo({
        url: '/pages/wallet/withdraw/withdraw'
      })
    },
    
    goToTransactions() {
      uni.navigateTo({
        url: '/pages/wallet/transactions/transactions'
      })
    }
  }
}
</script>

<style scoped>
.container {
  min-height: 100vh;
  background-color: #f5f5f5;
  padding: 20rpx;
}

/* 余额卡片 */
.balance-card {
  background: linear-gradient(135deg, #007AFF 0%, #5856D6 100%);
  border-radius: 20rpx;
  padding: 40rpx;
  color: #ffffff;
  margin-bottom: 20rpx;
}

.balance-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.balance-label {
  font-size: 28rpx;
  opacity: 0.9;
}

.balance-eye {
  padding: 10rpx;
}

.balance-amount {
  margin: 20rpx 0;
}

.balance-amount .amount {
  font-size: 64rpx;
  font-weight: bold;
}

.balance-info {
  margin-bottom: 20rpx;
  opacity: 0.8;
  font-size: 24rpx;
}

.frozen-label {
  margin-right: 10rpx;
}

.balance-actions {
  display: flex;
  gap: 20rpx;
  margin-top: 30rpx;
}

.action-btn {
  flex: 1;
  height: 70rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 35rpx;
  background-color: rgba(255, 255, 255, 0.2);
}

.action-btn .btn-text {
  font-size: 28rpx;
  color: #ffffff;
}

/* 收入统计卡片 */
.income-card {
  background-color: #ffffff;
  border-radius: 16rpx;
  padding: 30rpx;
  margin-bottom: 20rpx;
}

.card-title {
  font-size: 30rpx;
  font-weight: bold;
  color: #333333;
  margin-bottom: 20rpx;
}

.income-stats {
  display: flex;
  align-items: center;
}

.stat-item {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.stat-value {
  font-size: 36rpx;
  font-weight: bold;
  color: #007AFF;
  margin-bottom: 10rpx;
}

.stat-label {
  font-size: 24rpx;
  color: #999999;
}

.stat-divider {
  width: 1rpx;
  height: 60rpx;
  background-color: #eeeeee;
}

/* 功能菜单 */
.menu-card {
  background-color: #ffffff;
  border-radius: 16rpx;
  margin-bottom: 20rpx;
  overflow: hidden;
}

.menu-item {
  display: flex;
  align-items: center;
  padding: 30rpx;
  border-bottom: 1rpx solid #f5f5f5;
}

.menu-item:last-child {
  border-bottom: none;
}

.menu-icon {
  font-size: 40rpx;
  margin-right: 20rpx;
}

.menu-text {
  flex: 1;
  font-size: 30rpx;
  color: #333333;
}

.menu-arrow {
  font-size: 32rpx;
  color: #cccccc;
}

/* 最近交易 */
.recent-card {
  background-color: #ffffff;
  border-radius: 16rpx;
  padding: 30rpx;
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20rpx;
}

.card-more {
  font-size: 26rpx;
  color: #007AFF;
}

.transaction-list {
  /* 交易列表 */
}

.transaction-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 20rpx 0;
  border-bottom: 1rpx solid #f5f5f5;
}

.transaction-item:last-child {
  border-bottom: none;
}

.trans-left {
  display: flex;
  flex-direction: column;
}

.trans-type {
  font-size: 28rpx;
  font-weight: 500;
  margin-bottom: 6rpx;
}

.trans-desc {
  font-size: 24rpx;
  color: #666666;
  margin-bottom: 4rpx;
}

.trans-time {
  font-size: 22rpx;
  color: #999999;
}

.trans-right {
  text-align: right;
}

.trans-amount {
  font-size: 32rpx;
  font-weight: bold;
}

.amount-positive {
  color: #4caf50;
}

.amount-negative {
  color: #f44336;
}

.empty-list {
  padding: 60rpx 0;
  text-align: center;
}

.empty-text {
  font-size: 28rpx;
  color: #999999;
}
</style>
