<template>
  <view class="container">
    <!-- 顶部欢迎区域 -->
    <view class="welcome-section card">
      <view class="welcome-text">
        <text class="title">校园快递代取</text>
        <text class="subtitle">让取快递更轻松</text>
      </view>
    </view>

    <!-- 快捷操作区域 -->
    <view class="quick-actions">
      <view class="action-item" @click="goToCreateOrder">
        <view class="action-icon">📦</view>
        <text class="action-text">发布订单</text>
      </view>
      <view class="action-item" @click="goToOrderHall">
        <view class="action-icon">🏃</view>
        <text class="action-text">订单大厅</text>
      </view>
      <view class="action-item" @click="goToMyOrders">
        <view class="action-icon">📋</view>
        <text class="action-text">我的订单</text>
      </view>
      <view class="action-item" @click="goToWallet">
        <view class="action-icon">💰</view>
        <text class="action-text">我的钱包</text>
      </view>
    </view>

    <!-- 使用说明 -->
    <view class="guide-section card">
      <view class="section-title">使用指南</view>
      <view class="guide-list">
        <view class="guide-item">
          <text class="step">1</text>
          <text class="desc">完善个人信息（手机号、宿舍）</text>
        </view>
        <view class="guide-item">
          <text class="step">2</text>
          <text class="desc">充值虚拟余额</text>
        </view>
        <view class="guide-item">
          <text class="step">3</text>
          <text class="desc">发布代取订单，等待跑腿员接单</text>
        </view>
        <view class="guide-item">
          <text class="step">4</text>
          <text class="desc">快递送达后确认收货并评价</text>
        </view>
      </view>
    </view>
  </view>
</template>

<script>
export default {
  data() {
    return {}
  },
  onShow() {
    // 页面显示时检查登录状态
    this.checkLogin()
  },
  methods: {
    // 检查登录状态
    checkLogin() {
      const token = uni.getStorageSync('token')
      if (!token) {
        // 可以在这里提示用户登录，但不强制跳转
        console.log('用户未登录')
      }
    },
    // 跳转到发布订单页面
    goToCreateOrder() {
      if (!this.checkLoginRequired()) return
      uni.navigateTo({
        url: '/pages/order/create/create'
      })
    },
    // 跳转到订单大厅
    goToOrderHall() {
      uni.switchTab({
        url: '/pages/hall/hall'
      })
    },
    // 跳转到我的订单
    goToMyOrders() {
      uni.switchTab({
        url: '/pages/order/list/list'
      })
    },
    // 跳转到钱包
    goToWallet() {
      if (!this.checkLoginRequired()) return
      uni.navigateTo({
        url: '/pages/wallet/wallet'
      })
    },
    // 检查是否需要登录
    checkLoginRequired() {
      const token = uni.getStorageSync('token')
      if (!token) {
        uni.showModal({
          title: '提示',
          content: '请先登录后再操作',
          confirmText: '去登录',
          success: (res) => {
            if (res.confirm) {
              uni.navigateTo({
                url: '/pages/login/login'
              })
            }
          }
        })
        return false
      }
      return true
    }
  }
}
</script>

<style scoped>
.container {
  padding: 20rpx;
  background-color: #f5f5f5;
  min-height: 100vh;
}

.card {
  background-color: #ffffff;
  border-radius: 16rpx;
  box-shadow: 0 2rpx 12rpx rgba(0, 0, 0, 0.05);
}

.welcome-section {
  background: linear-gradient(135deg, #007AFF 0%, #00C6FF 100%);
  color: #ffffff;
  padding: 40rpx;
}

.welcome-text {
  display: flex;
  flex-direction: column;
}

.welcome-text .title {
  font-size: 40rpx;
  font-weight: bold;
  margin-bottom: 10rpx;
}

.welcome-text .subtitle {
  font-size: 28rpx;
  opacity: 0.9;
}

.quick-actions {
  display: flex;
  flex-direction: row;
  flex-wrap: wrap;
  justify-content: space-between;
  margin: 20rpx 0;
}

.action-item {
  width: 48%;
  background-color: #ffffff;
  border-radius: 16rpx;
  padding: 40rpx 30rpx;
  margin-bottom: 16rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  box-shadow: 0 2rpx 12rpx rgba(0, 0, 0, 0.05);
  box-sizing: border-box;
}

.action-item:active {
  background-color: #f5f5f5;
}

.action-icon {
  font-size: 56rpx;
  margin-bottom: 16rpx;
}

.action-text {
  font-size: 28rpx;
  color: #333333;
  font-weight: 500;
}

.guide-section {
  margin-top: 10rpx;
  padding: 30rpx;
}

.section-title {
  font-size: 32rpx;
  font-weight: bold;
  margin-bottom: 20rpx;
  color: #333333;
}

.guide-list {
  display: flex;
  flex-direction: column;
}

.guide-item {
  display: flex;
  align-items: center;
  padding: 16rpx 0;
  border-bottom: 1rpx solid #f0f0f0;
}

.guide-item:last-child {
  border-bottom: none;
}

.guide-item .step {
  width: 44rpx;
  height: 44rpx;
  background-color: #007AFF;
  color: #ffffff;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 26rpx;
  margin-right: 20rpx;
  flex-shrink: 0;
}

.guide-item .desc {
  font-size: 28rpx;
  color: #666666;
  line-height: 1.4;
}
</style>
