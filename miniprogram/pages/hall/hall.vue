<template>
  <view class="container">
    <!-- 顶部提示（非跑腿员） -->
    <view v-if="!isRunner" class="not-runner-tip">
      <view class="tip-icon">🏃</view>
      <text class="tip-text">您还不是跑腿员，无法接单</text>
      <button class="apply-btn" @click="goToApply">申请成为跑腿员</button>
    </view>

    <!-- 跑腿员视图 -->
    <template v-else>
      <!-- 统计信息 -->
      <view class="stats-card">
        <view class="stat-item">
          <text class="stat-value">{{ runnerStats.in_progress || 0 }}</text>
          <text class="stat-label">进行中</text>
        </view>
        <view class="stat-divider"></view>
        <view class="stat-item">
          <text class="stat-value">{{ runnerStats.today_completed || 0 }}</text>
          <text class="stat-label">今日完成</text>
        </view>
        <view class="stat-divider"></view>
        <view class="stat-item">
          <text class="stat-value">¥{{ runnerStats.today_income || '0.00' }}</text>
          <text class="stat-label">今日收入</text>
        </view>
      </view>

      <!-- 接单限制提示 -->
      <view v-if="reachOrderLimit" class="limit-tip">
        <text class="limit-icon">⚠️</text>
        <text class="limit-text">您已有3个进行中的订单，暂时无法接单</text>
      </view>

      <!-- 订单列表 -->
      <scroll-view 
        scroll-y 
        class="order-list"
        refresher-enabled
        :refresher-triggered="refreshing"
        @refresherrefresh="onRefresh"
        @scrolltolower="onLoadMore"
      >
        <!-- 订单卡片 -->
        <view 
          v-for="order in orderList" 
          :key="order.id"
          class="order-card"
        >
          <!-- 卡片头部 -->
          <view class="card-header">
            <view class="order-time">
              <text class="time-icon">🕐</text>
              <text>{{ formatTime(order.created_at) }}</text>
            </view>
            <view class="package-tag" :class="order.package_type">
              {{ order.package_type_display }}
            </view>
          </view>

          <!-- 配送信息 -->
          <view class="delivery-info">
            <view class="location-row">
              <view class="location-icon from">取</view>
              <view class="location-content">
                <text class="location-name">{{ order.station_name }}</text>
              </view>
            </view>
            <view class="location-arrow">
              <view class="arrow-line"></view>
              <text class="arrow-icon">↓</text>
            </view>
            <view class="location-row">
              <view class="location-icon to">送</view>
              <view class="location-content">
                <text class="location-name">{{ order.dormitory_name }}</text>
                <text class="location-detail">{{ order.address_detail }}</text>
              </view>
            </view>
          </view>

          <!-- 取件码 -->
          <view class="pickup-info">
            <text class="pickup-label">取件码</text>
            <text class="pickup-code">{{ order.pickup_code }}</text>
          </view>

          <!-- 卡片底部 -->
          <view class="card-footer">
            <view class="commission-info">
              <text class="commission-label">预计佣金</text>
              <text class="commission-value">¥{{ order.commission }}</text>
            </view>
            <button 
              class="accept-btn"
              :disabled="reachOrderLimit"
              @click="handleAccept(order)"
            >
              {{ reachOrderLimit ? '已达上限' : '立即接单' }}
            </button>
          </view>
        </view>

        <!-- 加载状态 -->
        <view v-if="loading && !refreshing" class="loading-wrapper">
          <text class="loading-text">加载中...</text>
        </view>

        <!-- 没有更多 -->
        <view v-if="!hasMore && orderList.length > 0" class="no-more">
          <text>没有更多订单了</text>
        </view>

        <!-- 空状态 -->
        <view v-if="!loading && orderList.length === 0" class="empty-state">
          <view class="empty-icon">📭</view>
          <text class="empty-text">暂无待接订单</text>
          <text class="empty-sub">休息一下，稍后再来看看吧</text>
        </view>
      </scroll-view>
    </template>
  </view>
</template>

<script>
import { orderApi, userApi } from '@/api'

export default {
  data() {
    return {
      // 用户信息
      userInfo: null,
      isRunner: false,
      // 跑腿员统计
      runnerStats: {
        in_progress: 0,
        today_completed: 0,
        today_income: '0.00'
      },
      // 订单列表
      orderList: [],
      // 分页
      page: 1,
      pageSize: 10,
      hasMore: true,
      // 状态
      loading: false,
      refreshing: false
    }
  },
  computed: {
    // 是否达到接单上限
    reachOrderLimit() {
      return this.runnerStats.in_progress >= 3
    }
  },
  onLoad() {
    this.checkUserRole()
  },
  onShow() {
    // 每次显示页面时刷新
    if (this.isRunner) {
      this.refreshData()
    } else {
      this.checkUserRole()
    }
  },
  methods: {
    // 检查用户角色
    async checkUserRole() {
      try {
        const res = await userApi.getProfile()
        // 后端返回格式: { code: 0, data: { role: ... } }
        const userData = res.data || res
        this.userInfo = userData
        // role: 0-普通用户, 1-跑腿员, 2-管理员
        this.isRunner = userData.role >= 1
        
        if (this.isRunner) {
          this.loadRunnerStats()
          this.loadOrders(true)
        }
      } catch (error) {
        console.error('获取用户信息失败:', error)
        this.isRunner = false
      }
    },

    // 加载跑腿员统计
    async loadRunnerStats() {
      try {
        // 获取跑腿员订单统计
        const res = await orderApi.getRunnerOrders({ stats: true })
        // 后端返回格式: { code: 0, data: { stats: {...}, results: [...] } }
        const data = res.data || res
        if (data.stats) {
          this.runnerStats = data.stats
        }
      } catch (error) {
        console.error('加载统计失败:', error)
      }
    },

    // 加载订单大厅列表
    async loadOrders(isRefresh = false) {
      if (this.loading) return
      if (!isRefresh && !this.hasMore) return
      
      this.loading = true
      
      try {
        const params = {
          page: this.page,
          page_size: this.pageSize
        }
        
        const res = await orderApi.getHall(params)
        // 后端返回格式: { code: 0, data: { results: [...], count: ... } }
        const data = res.data || res
        const list = data.results || data || []
        
        if (isRefresh) {
          this.orderList = list
        } else {
          this.orderList = [...this.orderList, ...list]
        }
        
        // 判断是否还有更多
        this.hasMore = list.length >= this.pageSize
        if (this.hasMore) {
          this.page++
        }
      } catch (error) {
        console.error('加载订单列表失败:', error)
        uni.showToast({ title: '加载失败', icon: 'none' })
      } finally {
        this.loading = false
        this.refreshing = false
      }
    },

    // 刷新数据
    refreshData() {
      this.page = 1
      this.hasMore = true
      this.loadRunnerStats()
      this.loadOrders(true)
    },

    // 下拉刷新
    onRefresh() {
      this.refreshing = true
      this.refreshData()
    },

    // 加载更多
    onLoadMore() {
      if (!this.loading && this.hasMore) {
        this.loadOrders()
      }
    },

    // 格式化时间
    formatTime(timeStr) {
      if (!timeStr) return ''
      const date = new Date(timeStr)
      const now = new Date()
      const diff = now - date
      
      // 1分钟内
      if (diff < 60 * 1000) {
        return '刚刚'
      }
      // 1小时内
      if (diff < 60 * 60 * 1000) {
        return Math.floor(diff / (60 * 1000)) + '分钟前'
      }
      // 今天
      if (date.toDateString() === now.toDateString()) {
        const hours = date.getHours().toString().padStart(2, '0')
        const minutes = date.getMinutes().toString().padStart(2, '0')
        return `今天 ${hours}:${minutes}`
      }
      // 其他
      const month = (date.getMonth() + 1).toString().padStart(2, '0')
      const day = date.getDate().toString().padStart(2, '0')
      const hours = date.getHours().toString().padStart(2, '0')
      const minutes = date.getMinutes().toString().padStart(2, '0')
      return `${month}-${day} ${hours}:${minutes}`
    },

    // 接单
    handleAccept(order) {
      if (this.reachOrderLimit) {
        uni.showToast({ title: '已达接单上限', icon: 'none' })
        return
      }

      uni.showModal({
        title: '确认接单',
        content: `确定接取这个订单吗？\n取件地点：${order.station_name}\n配送地点：${order.dormitory_name}\n预计佣金：¥${order.commission}`,
        success: async (res) => {
          if (res.confirm) {
            try {
              await orderApi.accept(order.id)
              uni.showToast({ title: '接单成功', icon: 'success' })
              // 刷新列表和统计
              this.refreshData()
              // 跳转到我的配送页面
              setTimeout(() => {
                uni.navigateTo({
                  url: '/pages/runner/orders/orders'
                })
              }, 1500)
            } catch (error) {
              console.error('接单失败:', error)
              uni.showToast({ title: error.message || '接单失败', icon: 'none' })
            }
          }
        }
      })
    },

    // 跳转申请页面
    goToApply() {
      uni.navigateTo({
        url: '/pages/runner/apply/apply'
      })
    }
  }
}
</script>

<style scoped>
.container {
  min-height: 100vh;
  background-color: #f5f5f5;
}

/* 非跑腿员提示 */
.not-runner-tip {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 100rpx 40rpx;
  background-color: #ffffff;
  margin: 20rpx;
  border-radius: 16rpx;
}

.tip-icon {
  font-size: 80rpx;
  margin-bottom: 30rpx;
}

.tip-text {
  font-size: 30rpx;
  color: #666666;
  margin-bottom: 40rpx;
}

.apply-btn {
  padding: 24rpx 60rpx;
  background-color: #007AFF;
  color: #ffffff;
  font-size: 30rpx;
  border-radius: 40rpx;
  border: none;
}

/* 统计卡片 */
.stats-card {
  display: flex;
  align-items: center;
  justify-content: space-around;
  background-color: #ffffff;
  margin: 20rpx;
  padding: 30rpx 20rpx;
  border-radius: 16rpx;
  box-shadow: 0 2rpx 10rpx rgba(0, 0, 0, 0.05);
}

.stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  flex: 1;
}

.stat-value {
  font-size: 40rpx;
  font-weight: bold;
  color: #333333;
}

.stat-label {
  font-size: 24rpx;
  color: #999999;
  margin-top: 8rpx;
}

.stat-divider {
  width: 1rpx;
  height: 60rpx;
  background-color: #e0e0e0;
}

/* 接单限制提示 */
.limit-tip {
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: #fff3e0;
  margin: 0 20rpx 20rpx;
  padding: 20rpx;
  border-radius: 12rpx;
}

.limit-icon {
  font-size: 28rpx;
  margin-right: 10rpx;
}

.limit-text {
  font-size: 26rpx;
  color: #ff9800;
}

/* 订单列表 */
.order-list {
  height: calc(100vh - 200rpx);
  padding: 0 20rpx 20rpx;
}

/* 订单卡片 */
.order-card {
  background-color: #ffffff;
  border-radius: 16rpx;
  margin-bottom: 20rpx;
  overflow: hidden;
  box-shadow: 0 2rpx 10rpx rgba(0, 0, 0, 0.05);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20rpx 24rpx;
  border-bottom: 1rpx solid #f5f5f5;
}

.order-time {
  display: flex;
  align-items: center;
  font-size: 24rpx;
  color: #999999;
}

.time-icon {
  margin-right: 8rpx;
}

.package-tag {
  font-size: 22rpx;
  padding: 6rpx 16rpx;
  border-radius: 20rpx;
}

.package-tag.small {
  background-color: #e3f2fd;
  color: #2196f3;
}

.package-tag.large {
  background-color: #fff3e0;
  color: #ff9800;
}

.package-tag.urgent {
  background-color: #fce4ec;
  color: #e91e63;
}

/* 配送信息 */
.delivery-info {
  padding: 24rpx;
}

.location-row {
  display: flex;
  align-items: flex-start;
}

.location-icon {
  width: 44rpx;
  height: 44rpx;
  border-radius: 8rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24rpx;
  color: #ffffff;
  margin-right: 16rpx;
  flex-shrink: 0;
}

.location-icon.from {
  background-color: #007AFF;
}

.location-icon.to {
  background-color: #4caf50;
}

.location-content {
  display: flex;
  flex-direction: column;
  flex: 1;
}

.location-name {
  font-size: 30rpx;
  color: #333333;
  font-weight: 500;
}

.location-detail {
  font-size: 26rpx;
  color: #666666;
  margin-top: 4rpx;
}

.location-arrow {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin: 10rpx 0 10rpx 20rpx;
  padding-left: 2rpx;
}

.arrow-line {
  width: 2rpx;
  height: 20rpx;
  background-color: #e0e0e0;
}

.arrow-icon {
  font-size: 24rpx;
  color: #cccccc;
}

/* 取件码 */
.pickup-info {
  display: flex;
  align-items: center;
  padding: 16rpx 24rpx;
  background-color: #f8f9fa;
  margin: 0 24rpx;
  border-radius: 8rpx;
}

.pickup-label {
  font-size: 26rpx;
  color: #666666;
  margin-right: 16rpx;
}

.pickup-code {
  font-size: 30rpx;
  color: #007AFF;
  font-weight: bold;
  letter-spacing: 2rpx;
}

/* 卡片底部 */
.card-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20rpx 24rpx;
  border-top: 1rpx solid #f5f5f5;
  margin-top: 16rpx;
}

.commission-info {
  display: flex;
  flex-direction: column;
}

.commission-label {
  font-size: 24rpx;
  color: #999999;
}

.commission-value {
  font-size: 36rpx;
  color: #f44336;
  font-weight: bold;
  margin-top: 4rpx;
}

.accept-btn {
  padding: 20rpx 50rpx;
  background-color: #007AFF;
  color: #ffffff;
  font-size: 28rpx;
  border-radius: 40rpx;
  border: none;
}

.accept-btn[disabled] {
  background-color: #cccccc;
  color: #ffffff;
}

/* 加载状态 */
.loading-wrapper {
  display: flex;
  justify-content: center;
  padding: 30rpx;
}

.loading-text {
  font-size: 26rpx;
  color: #999999;
}

/* 没有更多 */
.no-more {
  display: flex;
  justify-content: center;
  padding: 30rpx;
}

.no-more text {
  font-size: 26rpx;
  color: #cccccc;
}

/* 空状态 */
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 100rpx 0;
}

.empty-icon {
  font-size: 100rpx;
  margin-bottom: 30rpx;
}

.empty-text {
  font-size: 32rpx;
  color: #666666;
  margin-bottom: 10rpx;
}

.empty-sub {
  font-size: 26rpx;
  color: #999999;
}
</style>
