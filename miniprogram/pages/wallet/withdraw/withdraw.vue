<template>
  <view class="container">
    <!-- 可提现金额 -->
    <view class="balance-section">
      <text class="balance-label">可提现金额</text>
      <text class="balance-value">¥{{ formatMoney(availableBalance) }}</text>
      <text class="balance-tip">账户余额：¥{{ formatMoney(totalBalance) }}</text>
    </view>

    <!-- 提现金额输入 -->
    <view class="amount-section">
      <view class="section-title">提现金额</view>
      <view class="amount-input-wrapper">
        <text class="currency-symbol">¥</text>
        <input 
          class="amount-input"
          type="digit"
          v-model="withdrawAmount"
          placeholder="请输入提现金额"
        />
        <text class="withdraw-all" @click="withdrawAll">全部提现</text>
      </view>
      <text class="input-tip">提现金额范围：1.00 - 5000.00 元</text>
    </view>

    <!-- 提现说明 -->
    <view class="notice-section">
      <view class="section-title">提现说明</view>
      <view class="notice-list">
        <view class="notice-item">
          <text class="notice-dot">•</text>
          <text class="notice-text">本系统为模拟提现，无需真实银行卡</text>
        </view>
        <view class="notice-item">
          <text class="notice-dot">•</text>
          <text class="notice-text">提现金额将立即从余额中扣除</text>
        </view>
        <view class="notice-item">
          <text class="notice-dot">•</text>
          <text class="notice-text">仅跑腿员可使用提现功能</text>
        </view>
        <view class="notice-item">
          <text class="notice-dot">•</text>
          <text class="notice-text">提现后可在交易记录中查看</text>
        </view>
      </view>
    </view>

    <!-- 提现按钮 -->
    <view class="submit-section">
      <view class="withdraw-summary" v-if="withdrawAmount">
        <text class="summary-label">提现金额：</text>
        <text class="summary-value">¥{{ formatMoney(withdrawAmount) }}</text>
      </view>
      <button 
        class="submit-btn" 
        :class="{ disabled: !canSubmit }"
        :disabled="!canSubmit || submitting"
        @click="handleWithdraw"
      >
        {{ submitting ? '提现中...' : '确认提现' }}
      </button>
    </view>
  </view>
</template>

<script>
import walletApi from '@/api/wallet'
import { formatMoney } from '@/utils/index'

export default {
  data() {
    return {
      totalBalance: '0.00',
      availableBalance: '0.00',
      withdrawAmount: '',
      submitting: false
    }
  },
  computed: {
    canSubmit() {
      const amount = parseFloat(this.withdrawAmount)
      const available = parseFloat(this.availableBalance)
      return amount >= 1 && amount <= 5000 && amount <= available
    }
  },
  onLoad() {
    this.checkRunnerRole()
    this.loadBalance()
  },
  methods: {
    formatMoney,
    
    checkRunnerRole() {
      const userInfo = uni.getStorageSync('userInfo')
      if (!userInfo || userInfo.role !== 1) {
        uni.showModal({
          title: '提示',
          content: '仅跑腿员可使用提现功能',
          showCancel: false,
          success: () => {
            uni.navigateBack()
          }
        })
      }
    },
    
    async loadBalance() {
      try {
        // 获取收入统计，包含可提现金额
        const res = await walletApi.getIncomeStats()
        if (res.code === 200 && res.data) {
          this.totalBalance = res.data.balance
          this.availableBalance = res.data.available_balance
        }
      } catch (e) {
        console.error('获取余额失败:', e)
        // 降级使用普通余额接口
        try {
          const balanceRes = await walletApi.getBalance()
          if (balanceRes.code === 200 && balanceRes.data) {
            this.totalBalance = balanceRes.data.balance
            this.availableBalance = balanceRes.data.available_balance
          }
        } catch (err) {
          console.error('获取余额失败:', err)
        }
      }
    },
    
    withdrawAll() {
      const available = parseFloat(this.availableBalance)
      if (available > 0) {
        // 限制最大提现金额为5000
        this.withdrawAmount = Math.min(available, 5000).toFixed(2)
      }
    },
    
    async handleWithdraw() {
      if (!this.canSubmit || this.submitting) return
      
      const amount = parseFloat(this.withdrawAmount)
      const available = parseFloat(this.availableBalance)
      
      // 验证金额
      if (amount > available) {
        uni.showToast({
          title: '可提现余额不足',
          icon: 'none'
        })
        return
      }
      
      // 二次确认
      uni.showModal({
        title: '确认提现',
        content: `确定提现 ¥${this.formatMoney(amount)} 吗？`,
        success: async (res) => {
          if (res.confirm) {
            await this.doWithdraw(amount)
          }
        }
      })
    },
    
    async doWithdraw(amount) {
      this.submitting = true
      
      try {
        const res = await walletApi.withdraw({ amount: amount })
        
        if (res.code === 200) {
          uni.showToast({
            title: '提现成功',
            icon: 'success'
          })
          
          // 更新余额显示
          this.totalBalance = res.data.balance
          this.availableBalance = res.data.balance
          
          // 重置输入
          this.withdrawAmount = ''
          
          // 延迟返回
          setTimeout(() => {
            uni.navigateBack()
          }, 1500)
        } else {
          uni.showToast({
            title: res.message || '提现失败',
            icon: 'none'
          })
        }
      } catch (e) {
        console.error('提现失败:', e)
        uni.showToast({
          title: e.message || '提现失败，请重试',
          icon: 'none'
        })
      } finally {
        this.submitting = false
      }
    }
  }
}
</script>

<style scoped>
.container {
  min-height: 100vh;
  background-color: #f5f5f5;
  padding-bottom: 200rpx;
}

/* 可提现金额 */
.balance-section {
  background: linear-gradient(135deg, #4caf50 0%, #2e7d32 100%);
  padding: 50rpx 40rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
  color: #ffffff;
}

.balance-label {
  font-size: 28rpx;
  opacity: 0.9;
  margin-bottom: 10rpx;
}

.balance-value {
  font-size: 56rpx;
  font-weight: bold;
  margin-bottom: 10rpx;
}

.balance-tip {
  font-size: 24rpx;
  opacity: 0.8;
}

/* 提现金额输入 */
.amount-section {
  background-color: #ffffff;
  margin-top: 20rpx;
  padding: 30rpx;
}

.section-title {
  font-size: 30rpx;
  font-weight: bold;
  color: #333333;
  margin-bottom: 20rpx;
}

.amount-input-wrapper {
  display: flex;
  align-items: center;
  background-color: #f5f5f5;
  border-radius: 12rpx;
  padding: 0 20rpx;
  height: 100rpx;
}

.currency-symbol {
  font-size: 40rpx;
  font-weight: bold;
  color: #333333;
  margin-right: 10rpx;
}

.amount-input {
  flex: 1;
  font-size: 36rpx;
  color: #333333;
}

.withdraw-all {
  font-size: 26rpx;
  color: #007AFF;
  padding: 10rpx 20rpx;
}

.input-tip {
  font-size: 24rpx;
  color: #999999;
  margin-top: 16rpx;
  display: block;
}

/* 提现说明 */
.notice-section {
  background-color: #ffffff;
  margin-top: 20rpx;
  padding: 30rpx;
}

.notice-list {
  /* 说明列表 */
}

.notice-item {
  display: flex;
  align-items: flex-start;
  margin-bottom: 16rpx;
}

.notice-item:last-child {
  margin-bottom: 0;
}

.notice-dot {
  color: #4caf50;
  margin-right: 10rpx;
  font-size: 24rpx;
}

.notice-text {
  font-size: 26rpx;
  color: #666666;
  line-height: 1.5;
}

/* 提交区域 */
.submit-section {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  background-color: #ffffff;
  padding: 20rpx 30rpx;
  padding-bottom: calc(20rpx + env(safe-area-inset-bottom));
  box-shadow: 0 -2rpx 10rpx rgba(0, 0, 0, 0.05);
}

.withdraw-summary {
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 20rpx;
}

.summary-label {
  font-size: 28rpx;
  color: #666666;
}

.summary-value {
  font-size: 36rpx;
  font-weight: bold;
  color: #4caf50;
}

.submit-btn {
  width: 100%;
  height: 90rpx;
  background-color: #4caf50;
  color: #ffffff;
  font-size: 32rpx;
  font-weight: bold;
  border-radius: 45rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  border: none;
}

.submit-btn.disabled {
  background-color: #cccccc;
}

.submit-btn::after {
  border: none;
}
</style>
