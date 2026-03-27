<template>
  <view class="container">
    <!-- 当前余额 -->
    <view class="balance-section">
      <text class="balance-label">当前余额</text>
      <text class="balance-value">¥{{ formatMoney(currentBalance) }}</text>
    </view>

    <!-- 充值金额选择 -->
    <view class="amount-section">
      <view class="section-title">选择充值金额</view>
      <view class="amount-grid">
        <view 
          class="amount-item" 
          :class="{ active: selectedAmount === item }"
          v-for="item in amountOptions" 
          :key="item"
          @click="selectAmount(item)"
        >
          <text class="amount-value">¥{{ item }}</text>
        </view>
      </view>
    </view>

    <!-- 自定义金额 -->
    <view class="custom-section">
      <view class="section-title">自定义金额</view>
      <view class="custom-input-wrapper">
        <text class="currency-symbol">¥</text>
        <input 
          class="custom-input"
          type="digit"
          v-model="customAmount"
          placeholder="请输入充值金额"
          @input="onCustomInput"
        />
      </view>
      <text class="input-tip">充值金额范围：0.01 - 10000.00 元</text>
    </view>

    <!-- 充值说明 -->
    <view class="notice-section">
      <view class="section-title">充值说明</view>
      <view class="notice-list">
        <view class="notice-item">
          <text class="notice-dot">•</text>
          <text class="notice-text">本系统为模拟充值，无需真实支付</text>
        </view>
        <view class="notice-item">
          <text class="notice-dot">•</text>
          <text class="notice-text">充值金额将立即到账</text>
        </view>
        <view class="notice-item">
          <text class="notice-dot">•</text>
          <text class="notice-text">充值后可用于支付快递代取订单</text>
        </view>
      </view>
    </view>

    <!-- 充值按钮 -->
    <view class="submit-section">
      <view class="recharge-summary">
        <text class="summary-label">充值金额：</text>
        <text class="summary-value">¥{{ formatMoney(finalAmount) }}</text>
      </view>
      <button 
        class="submit-btn" 
        :class="{ disabled: !canSubmit }"
        :disabled="!canSubmit || submitting"
        @click="handleRecharge"
      >
        {{ submitting ? '充值中...' : '确认充值' }}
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
      currentBalance: '0.00',
      amountOptions: [10, 20, 50, 100, 200, 500],
      selectedAmount: null,
      customAmount: '',
      submitting: false
    }
  },
  computed: {
    finalAmount() {
      if (this.customAmount && parseFloat(this.customAmount) > 0) {
        return parseFloat(this.customAmount)
      }
      return this.selectedAmount || 0
    },
    canSubmit() {
      const amount = this.finalAmount
      return amount >= 0.01 && amount <= 10000
    }
  },
  onLoad() {
    this.loadBalance()
  },
  methods: {
    formatMoney,
    
    async loadBalance() {
      try {
        const res = await walletApi.getBalance()
        // 后端返回格式: { code: 0, data: {...} }
        if (res.code === 0 && res.data) {
          this.currentBalance = res.data.balance
        }
      } catch (e) {
        console.error('获取余额失败:', e)
      }
    },
    
    selectAmount(amount) {
      this.selectedAmount = amount
      this.customAmount = ''
    },
    
    onCustomInput() {
      if (this.customAmount) {
        this.selectedAmount = null
      }
    },
    
    async handleRecharge() {
      if (!this.canSubmit || this.submitting) return
      
      const amount = this.finalAmount
      
      // 二次确认
      uni.showModal({
        title: '确认充值',
        content: `确定充值 ¥${this.formatMoney(amount)} 吗？`,
        success: async (res) => {
          if (res.confirm) {
            await this.doRecharge(amount)
          }
        }
      })
    },
    
    async doRecharge(amount) {
      this.submitting = true
      
      try {
        const res = await walletApi.recharge({ amount: amount })
        
        // 后端返回格式: { code: 0, data: {...} }
        if (res.code === 0) {
          uni.showToast({
            title: '充值成功',
            icon: 'success'
          })
          
          // 更新余额显示
          this.currentBalance = res.data.balance
          
          // 重置选择
          this.selectedAmount = null
          this.customAmount = ''
          
          // 延迟返回
          setTimeout(() => {
            uni.navigateBack()
          }, 1500)
        } else {
          uni.showToast({
            title: res.message || '充值失败',
            icon: 'none'
          })
        }
      } catch (e) {
        console.error('充值失败:', e)
        uni.showToast({
          title: '充值失败，请重试',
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

/* 当前余额 */
.balance-section {
  background-color: #ffffff;
  padding: 40rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.balance-label {
  font-size: 28rpx;
  color: #999999;
  margin-bottom: 10rpx;
}

.balance-value {
  font-size: 48rpx;
  font-weight: bold;
  color: #333333;
}

/* 金额选择 */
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

.amount-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 20rpx;
}

.amount-item {
  width: calc(33.33% - 14rpx);
  height: 100rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: #f5f5f5;
  border-radius: 12rpx;
  border: 2rpx solid transparent;
  transition: all 0.2s;
}

.amount-item.active {
  background-color: #e6f2ff;
  border-color: #007AFF;
}

.amount-value {
  font-size: 32rpx;
  font-weight: bold;
  color: #333333;
}

.amount-item.active .amount-value {
  color: #007AFF;
}

/* 自定义金额 */
.custom-section {
  background-color: #ffffff;
  margin-top: 20rpx;
  padding: 30rpx;
}

.custom-input-wrapper {
  display: flex;
  align-items: center;
  background-color: #f5f5f5;
  border-radius: 12rpx;
  padding: 0 20rpx;
  height: 90rpx;
}

.currency-symbol {
  font-size: 36rpx;
  font-weight: bold;
  color: #333333;
  margin-right: 10rpx;
}

.custom-input {
  flex: 1;
  font-size: 32rpx;
  color: #333333;
}

.input-tip {
  font-size: 24rpx;
  color: #999999;
  margin-top: 16rpx;
  display: block;
}

/* 充值说明 */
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
  color: #007AFF;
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

.recharge-summary {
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
  color: #007AFF;
}

.submit-btn {
  width: 100%;
  height: 90rpx;
  background-color: #007AFF;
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
