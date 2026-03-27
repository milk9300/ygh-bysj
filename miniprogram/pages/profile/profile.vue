<template>
  <view class="container">
    <!-- 用户信息卡片 -->
    <view class="user-card" @click="goToEditInfo">
      <view class="user-avatar">
        <image 
          v-if="userInfo.avatar" 
          :src="userInfo.avatar" 
          mode="aspectFill"
          class="avatar-image"
        />
        <view v-else class="avatar-placeholder">
          <text>{{ userInfo.nickname ? userInfo.nickname.charAt(0) : '?' }}</text>
        </view>
      </view>
      <view class="user-info">
        <text class="user-name">{{ userInfo.nickname || '未设置昵称' }}</text>
        <view class="user-role">
          <text :class="['role-tag', `role-${userInfo.role}`]">
            {{ roleText }}
          </text>
        </view>
        <text class="user-phone" v-if="userInfo.phone">
          {{ formatPhone(userInfo.phone) }}
        </text>
        <text class="user-phone incomplete" v-else>
          未绑定手机号
        </text>
      </view>
      <text class="edit-arrow">›</text>
    </view>

    <!-- 信息完善提示 -->
    <view v-if="!isInfoComplete" class="info-tip" @click="goToEditInfo">
      <text class="tip-icon">⚠️</text>
      <text class="tip-text">请完善个人信息以使用完整功能</text>
      <text class="tip-arrow">去完善 ›</text>
    </view>

    <!-- 功能菜单 -->
    <view class="menu-section">
      <!-- 钱包入口 -->
      <view class="menu-item" @click="goToWallet">
        <view class="menu-icon wallet-icon">💰</view>
        <view class="menu-content">
          <text class="menu-title">我的钱包</text>
          <text class="menu-desc">余额、充值、提现</text>
        </view>
        <text class="menu-arrow">›</text>
      </view>

      <!-- 我的订单 -->
      <view class="menu-item" @click="goToOrders">
        <view class="menu-icon order-icon">📦</view>
        <view class="menu-content">
          <text class="menu-title">我的订单</text>
          <text class="menu-desc">查看历史订单</text>
        </view>
        <text class="menu-arrow">›</text>
      </view>

      <!-- 消息通知 -->
      <view class="menu-item" @click="goToNotifications">
        <view class="menu-icon notification-icon">🔔</view>
        <view class="menu-content">
          <text class="menu-title">消息通知</text>
          <text class="menu-desc">订单状态更新</text>
        </view>
        <view v-if="unreadCount > 0" class="unread-badge">
          {{ unreadCount > 99 ? '99+' : unreadCount }}
        </view>
        <text class="menu-arrow">›</text>
      </view>
    </view>

    <!-- 跑腿员功能区 -->
    <view class="menu-section">
      <view class="section-title">跑腿员服务</view>
      
      <!-- 跑腿员申请/我的配送 -->
      <view v-if="userInfo.role === 1" class="menu-item" @click="goToRunnerOrders">
        <view class="menu-icon runner-icon">🏃</view>
        <view class="menu-content">
          <text class="menu-title">我的配送</text>
          <text class="menu-desc">管理配送订单</text>
        </view>
        <text class="menu-arrow">›</text>
      </view>
      
      <view v-else class="menu-item" @click="goToRunnerApply">
        <view class="menu-icon runner-icon">🏃</view>
        <view class="menu-content">
          <text class="menu-title">申请成为跑腿员</text>
          <text class="menu-desc">{{ runnerApplyStatusText }}</text>
        </view>
        <text class="menu-arrow">›</text>
      </view>
    </view>

    <!-- 设置区域 -->
    <view class="menu-section">
      <view class="menu-item" @click="goToEditInfo">
        <view class="menu-icon setting-icon">⚙️</view>
        <view class="menu-content">
          <text class="menu-title">个人信息</text>
          <text class="menu-desc">修改手机号、宿舍信息</text>
        </view>
        <text class="menu-arrow">›</text>
      </view>

      <view class="menu-item" @click="goToFaceSetting">
        <view class="menu-icon face-icon">👤</view>
        <view class="menu-content">
          <text class="menu-title">人脸识别设置</text>
          <text class="menu-desc">绑定人脸，快速登录</text>
        </view>
        <text class="menu-arrow">›</text>
      </view>

      <view class="menu-item" @click="handleLogout">
        <view class="menu-icon logout-icon">🚪</view>
        <view class="menu-content">
          <text class="menu-title">退出登录</text>
          <text class="menu-desc">清除登录状态</text>
        </view>
        <text class="menu-arrow">›</text>
      </view>
    </view>
  </view>
</template>

<script>
import { userApi, notificationApi, request } from '@/api'
import { USER_ROLE, formatPhone } from '@/utils'

export default {
  data() {
    return {
      userInfo: {},
      unreadCount: 0,
      runnerApplyStatus: null
    }
  },
  computed: {
    roleText() {
      return USER_ROLE[this.userInfo.role] || '普通用户'
    },
    isInfoComplete() {
      return !!(this.userInfo.phone && this.userInfo.dormitory && this.userInfo.room_number)
    },
    runnerApplyStatusText() {
      if (this.runnerApplyStatus === 'pending') {
        return '审核中'
      } else if (this.runnerApplyStatus === 'rejected') {
        return '审核未通过，可重新申请'
      }
      return '赚取佣金'
    }
  },
  onShow() {
    // 每次显示页面时刷新数据
    this.loadUserInfo()
    this.loadUnreadCount()
    this.checkRunnerApplyStatus()
  },
  methods: {
    formatPhone,
    
    // 加载用户信息
    async loadUserInfo() {
      try {
        // 先从本地获取
        const localUserInfo = uni.getStorageSync('userInfo')
        if (localUserInfo) {
          this.userInfo = localUserInfo
        }
        
        // 从服务器获取最新信息
        const res = await userApi.getProfile()
        // 后端返回格式: { code: 0, data: {...} }
        if (res.code === 0 && res.data) {
          this.userInfo = res.data
          uni.setStorageSync('userInfo', res.data)
        }
      } catch (error) {
        console.error('加载用户信息失败:', error)
        // 如果获取失败且没有本地数据，跳转到登录页
        if (!this.userInfo.id) {
          this.redirectToLogin()
        }
      }
    },
    
    // 加载未读消息数量
    async loadUnreadCount() {
      try {
        const res = await notificationApi.getUnreadCount()
        // 后端返回格式: { code: 0, data: { unread_count: n } }
        if (res.code === 0 && res.data) {
          this.unreadCount = res.data.unread_count || 0
        }
      } catch (error) {
        console.error('加载未读消息数量失败:', error)
      }
    },
    
    // 检查跑腿员申请状态
    async checkRunnerApplyStatus() {
      if (this.userInfo.role === 1) return // 已是跑腿员
      
      try {
        const res = await userApi.getRunnerApplicationStatus()
        // 后端返回格式: { code: 0, data: { status: '...' } }
        if (res.code === 0 && res.data && res.data.status) {
          this.runnerApplyStatus = res.data.status
        }
      } catch (error) {
        // 可能没有申请记录，忽略错误
        this.runnerApplyStatus = null
      }
    },
    
    // 跳转到编辑信息页
    goToEditInfo() {
      uni.navigateTo({
        url: '/pages/profile/info/info'
      })
    },
    
    // 跳转到钱包页
    goToWallet() {
      uni.navigateTo({
        url: '/pages/wallet/wallet'
      })
    },
    
    // 跳转到订单列表
    goToOrders() {
      uni.switchTab({
        url: '/pages/order/list/list'
      })
    },
    
    // 跳转到消息通知
    goToNotifications() {
      uni.navigateTo({
        url: '/pages/notifications/notifications'
      })
    },
    
    // 跳转到跑腿员申请页
    goToRunnerApply() {
      uni.navigateTo({
        url: '/pages/runner/apply/apply'
      })
    },
    
    // 跳转到跑腿员订单管理
    goToRunnerOrders() {
      uni.navigateTo({
        url: '/pages/runner/orders/orders'
      })
    },
    
    // 跳转到人脸设置页
    goToFaceSetting() {
      uni.navigateTo({
        url: '/pages/profile/face/face'
      })
    },
    
    // 退出登录
    handleLogout() {
      uni.showModal({
        title: '提示',
        content: '确定要退出登录吗？',
        success: (res) => {
          if (res.confirm) {
            this.doLogout()
          }
        }
      })
    },
    
    // 执行退出登录
    doLogout() {
      // 清除 token 和用户信息
      request.clearToken()
      uni.removeStorageSync('userInfo')
      
      uni.showToast({
        title: '已退出登录',
        icon: 'success'
      })
      
      // 跳转到登录页
      setTimeout(() => {
        this.redirectToLogin()
      }, 1500)
    },
    
    // 跳转到登录页
    redirectToLogin() {
      uni.reLaunch({
        url: '/pages/login/login'
      })
    }
  }
}
</script>

<style scoped>
.container {
  min-height: 100vh;
  background-color: #f5f5f5;
  padding-bottom: 40rpx;
}

/* 用户信息卡片 */
.user-card {
  display: flex;
  align-items: center;
  background: linear-gradient(135deg, #007AFF 0%, #5856D6 100%);
  padding: 40rpx 30rpx;
  margin-bottom: 20rpx;
}

.user-avatar {
  width: 120rpx;
  height: 120rpx;
  border-radius: 60rpx;
  overflow: hidden;
  background-color: #ffffff;
  margin-right: 24rpx;
}

.avatar-image {
  width: 100%;
  height: 100%;
}

.avatar-placeholder {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: #e0e0e0;
}

.avatar-placeholder text {
  font-size: 48rpx;
  color: #666666;
  font-weight: bold;
}

.user-info {
  flex: 1;
}

.user-name {
  display: block;
  font-size: 36rpx;
  font-weight: bold;
  color: #ffffff;
  margin-bottom: 8rpx;
}

.user-role {
  margin-bottom: 8rpx;
}

.role-tag {
  display: inline-block;
  font-size: 22rpx;
  padding: 4rpx 16rpx;
  border-radius: 20rpx;
  background-color: rgba(255, 255, 255, 0.3);
  color: #ffffff;
}

.role-tag.role-1 {
  background-color: rgba(76, 175, 80, 0.8);
}

.role-tag.role-2 {
  background-color: rgba(244, 67, 54, 0.8);
}

.user-phone {
  font-size: 26rpx;
  color: rgba(255, 255, 255, 0.8);
}

.user-phone.incomplete {
  color: rgba(255, 193, 7, 0.9);
}

.edit-arrow {
  font-size: 40rpx;
  color: rgba(255, 255, 255, 0.6);
}

/* 信息完善提示 */
.info-tip {
  display: flex;
  align-items: center;
  background-color: #fff3cd;
  padding: 24rpx 30rpx;
  margin: 0 20rpx 20rpx;
  border-radius: 12rpx;
}

.tip-icon {
  font-size: 32rpx;
  margin-right: 12rpx;
}

.tip-text {
  flex: 1;
  font-size: 26rpx;
  color: #856404;
}

.tip-arrow {
  font-size: 26rpx;
  color: #007AFF;
}

/* 菜单区域 */
.menu-section {
  background-color: #ffffff;
  margin: 0 20rpx 20rpx;
  border-radius: 16rpx;
  overflow: hidden;
}

.section-title {
  font-size: 26rpx;
  color: #999999;
  padding: 20rpx 30rpx 10rpx;
}

.menu-item {
  display: flex;
  align-items: center;
  padding: 30rpx;
  border-bottom: 1rpx solid #f0f0f0;
}

.menu-item:last-child {
  border-bottom: none;
}

.menu-icon {
  width: 60rpx;
  height: 60rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 36rpx;
  margin-right: 20rpx;
}

.menu-content {
  flex: 1;
}

.menu-title {
  display: block;
  font-size: 30rpx;
  color: #333333;
  margin-bottom: 6rpx;
}

.menu-desc {
  display: block;
  font-size: 24rpx;
  color: #999999;
}

.menu-arrow {
  font-size: 32rpx;
  color: #cccccc;
}

.unread-badge {
  background-color: #f44336;
  color: #ffffff;
  font-size: 22rpx;
  padding: 4rpx 12rpx;
  border-radius: 20rpx;
  margin-right: 10rpx;
}
</style>
