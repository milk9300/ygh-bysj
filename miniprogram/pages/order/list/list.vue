<template>
  <view class="container">
    <!-- 状态筛选 Tab -->
    <view class="tabs-wrapper">
      <scroll-view scroll-x class="tabs-scroll">
        <view class="tabs">
          <view 
            v-for="tab in statusTabs" 
            :key="tab.value"
            :class="['tab-item', currentStatus === tab.value ? 'active' : '']"
            @click="handleTabChange(tab.value)"
          >
            <text class="tab-text">{{ tab.label }}</text>
            <view v-if="currentStatus === tab.value" class="tab-indicator"></view>
          </view>
        </view>
      </scroll-view>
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
        @click="goToDetail(order.id)"
      >
        <!-- 卡片头部 -->
        <view class="card-header">
          <view class="order-info">
            <text class="order-id">订单号：{{ order.id }}</text>
            <text class="order-time">{{ formatTime(order.created_at) }}</text>
          </view>
          <view :class="['order-status', `status-${order.status}`]">
            {{ order.status_display }}
          </view>
        </view>

        <!-- 卡片内容 -->
        <view class="card-content">
          <!-- 配送信息 -->
          <view class="delivery-info">
            <view class="location-item">
              <view class="location-icon from">取</view>
              <view class="location-text">
                <text class="location-name">{{ order.station_name }}</text>
              </view>
            </view>
            <view class="location-arrow">→</view>
            <view class="location-item">
              <view class="location-icon to">送</view>
              <view class="location-text">
                <text class="location-name">{{ order.dormitory_name }}</text>
                <text class="location-detail">{{ order.address_detail }}</text>
              </view>
            </view>
          </view>

          <!-- 包裹信息 -->
          <view class="package-info">
            <text class="package-type">{{ order.package_type_display }}</text>
            <text class="pickup-code">取件码：{{ order.pickup_code }}</text>
          </view>
        </view>

        <!-- 卡片底部 -->
        <view class="card-footer">
          <view class="price-info">
            <text class="price-label">配送费</text>
            <text class="price-value">¥{{ order.price }}</text>
          </view>
          <view class="action-btns">
            <button 
              v-if="Number(order.status) === 0" 
              class="action-btn cancel"
              @click.stop="handleCancel(order)"
            >
              取消订单
            </button>
            <button 
              v-if="Number(order.status) === 3" 
              class="action-btn primary"
              @click.stop="handleComplete(order)"
            >
              确认收货
            </button>
            <button 
              v-if="Number(order.status) === 4 && !order.has_review" 
              class="action-btn primary"
              @click.stop="goToReview(order)"
            >
              去评价
            </button>
            <button class="action-btn default" @click.stop="goToDetail(order.id)">
              查看详情
            </button>
          </view>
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
        <view class="empty-icon">📦</view>
        <text class="empty-text">暂无订单</text>
        <button class="empty-btn" @click="goToCreate">去发布订单</button>
      </view>
    </scroll-view>
  </view>
</template>

<script>
import { orderApi } from '@/api'

export default {
  data() {
    return {
      // 状态筛选 Tab
      statusTabs: [
        { label: '全部', value: '' },
        { label: '待接单', value: 0 },
        { label: '进行中', value: 'in_progress' },
        { label: '已完成', value: 4 },
        { label: '已取消', value: 5 }
      ],
      currentStatus: '',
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
  onLoad() {
    this.loadOrders()
  },
  onShow() {
    // 每次显示页面时刷新列表
    this.refreshOrders()
  },
  methods: {
    // 加载订单列表
    async loadOrders(isRefresh = false) {
      if (this.loading) return
      if (!isRefresh && !this.hasMore) return
      
      this.loading = true
      
      try {
        const params = {
          page: this.page,
          page_size: this.pageSize
        }
        
        // 状态筛选
        if (this.currentStatus !== '') {
          if (this.currentStatus === 'in_progress') {
            // 进行中包含：已接单(1)、已取件(2)、已送达(3)、申请取消中(6)
            params.status__in = '1,2,3,6'
          } else {
            params.status = this.currentStatus
          }
        }
        
        const res = await orderApi.getList(params)
        const list = res.results || res || []
        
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
    
    // 刷新订单列表
    refreshOrders() {
      this.page = 1
      this.hasMore = true
      this.loadOrders(true)
    },
    
    // 下拉刷新
    onRefresh() {
      this.refreshing = true
      this.refreshOrders()
    },
    
    // 加载更多
    onLoadMore() {
      if (!this.loading && this.hasMore) {
        this.loadOrders()
      }
    },
    
    // 切换状态 Tab
    handleTabChange(status) {
      if (this.currentStatus === status) return
      this.currentStatus = status
      this.refreshOrders()
    },
    
    // 格式化时间
    formatTime(timeStr) {
      if (!timeStr) return ''
      const date = new Date(timeStr)
      const month = (date.getMonth() + 1).toString().padStart(2, '0')
      const day = date.getDate().toString().padStart(2, '0')
      const hours = date.getHours().toString().padStart(2, '0')
      const minutes = date.getMinutes().toString().padStart(2, '0')
      return `${month}-${day} ${hours}:${minutes}`
    },
    
    // 跳转订单详情
    goToDetail(orderId) {
      uni.navigateTo({
        url: `/pages/order/detail/detail?id=${orderId}`
      })
    },
    
    // 跳转发布订单
    goToCreate() {
      uni.navigateTo({
        url: '/pages/order/create/create'
      })
    },
    
    // 跳转评价页面
    goToReview(order) {
      uni.navigateTo({
        url: `/pages/review/review?order_id=${order.id}&runner_id=${order.runner}`
      })
    },
    
    // 取消订单
    handleCancel(order) {
      uni.showModal({
        title: '取消订单',
        content: '确定要取消该订单吗？取消后将全额退款。',
        success: async (res) => {
          if (res.confirm) {
            try {
              await orderApi.cancel(order.id)
              uni.showToast({ title: '取消成功', icon: 'success' })
              this.refreshOrders()
            } catch (error) {
              console.error('取消订单失败:', error)
              uni.showToast({ title: error.message || '取消失败', icon: 'none' })
            }
          }
        }
      })
    },
    
    // 确认收货
    handleComplete(order) {
      uni.showModal({
        title: '确认收货',
        content: '确认已收到快递？确认后将结算跑腿员佣金。',
        success: async (res) => {
          if (res.confirm) {
            try {
              await orderApi.complete(order.id)
              uni.showToast({ title: '确认收货成功', icon: 'success' })
              this.refreshOrders()
            } catch (error) {
              console.error('确认收货失败:', error)
              uni.showToast({ title: error.message || '操作失败', icon: 'none' })
            }
          }
        }
      })
    }
  }
}
</script>

<style scoped>
.container {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background-color: #f5f5f5;
}

/* 状态筛选 Tab */
.tabs-wrapper {
  background-color: #ffffff;
  border-bottom: 1rpx solid #f0f0f0;
}

.tabs-scroll {
  white-space: nowrap;
}

.tabs {
  display: inline-flex;
  padding: 0 20rpx;
}

.tab-item {
  position: relative;
  padding: 24rpx 30rpx;
  display: inline-flex;
  flex-direction: column;
  align-items: center;
}

.tab-text {
  font-size: 28rpx;
  color: #666666;
}

.tab-item.active .tab-text {
  color: #007AFF;
  font-weight: 500;
}

.tab-indicator {
  position: absolute;
  bottom: 8rpx;
  width: 40rpx;
  height: 4rpx;
  background-color: #007AFF;
  border-radius: 2rpx;
}

/* 订单列表 */
.order-list {
  flex: 1;
  padding: 20rpx;
}

/* 订单卡片 */
.order-card {
  background-color: #ffffff;
  border-radius: 16rpx;
  margin-bottom: 20rpx;
  overflow: hidden;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 24rpx;
  border-bottom: 1rpx solid #f5f5f5;
}

.order-info {
  display: flex;
  flex-direction: column;
}

.order-id {
  font-size: 26rpx;
  color: #333333;
  font-weight: 500;
}

.order-time {
  font-size: 24rpx;
  color: #999999;
  margin-top: 4rpx;
}

.order-status {
  font-size: 24rpx;
  padding: 8rpx 16rpx;
  border-radius: 20rpx;
}

.order-status.status-0 {
  background-color: #fff3e0;
  color: #ff9800;
}

.order-status.status-1,
.order-status.status-2,
.order-status.status-3 {
  background-color: #e3f2fd;
  color: #2196f3;
}

.order-status.status-4 {
  background-color: #e8f5e9;
  color: #4caf50;
}

.order-status.status-5 {
  background-color: #f5f5f5;
  color: #999999;
}

.order-status.status-6 {
  background-color: #fce4ec;
  color: #e91e63;
}

.card-content {
  padding: 24rpx;
}

/* 配送信息 */
.delivery-info {
  display: flex;
  align-items: center;
  margin-bottom: 20rpx;
}

.location-item {
  display: flex;
  align-items: flex-start;
  flex: 1;
}

.location-icon {
  width: 40rpx;
  height: 40rpx;
  border-radius: 8rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 22rpx;
  color: #ffffff;
  margin-right: 12rpx;
  flex-shrink: 0;
}

.location-icon.from {
  background-color: #007AFF;
}

.location-icon.to {
  background-color: #4caf50;
}

.location-text {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.location-name {
  font-size: 28rpx;
  color: #333333;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.location-detail {
  font-size: 24rpx;
  color: #999999;
  margin-top: 4rpx;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.location-arrow {
  font-size: 28rpx;
  color: #cccccc;
  margin: 0 16rpx;
  flex-shrink: 0;
}

/* 包裹信息 */
.package-info {
  display: flex;
  align-items: center;
  gap: 20rpx;
}

.package-type {
  font-size: 24rpx;
  color: #666666;
  background-color: #f5f5f5;
  padding: 6rpx 16rpx;
  border-radius: 6rpx;
}

.pickup-code {
  font-size: 24rpx;
  color: #666666;
}

/* 卡片底部 */
.card-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20rpx 24rpx;
  border-top: 1rpx solid #f5f5f5;
  background-color: #fafafa;
}

.price-info {
  display: flex;
  align-items: baseline;
}

.price-label {
  font-size: 24rpx;
  color: #999999;
  margin-right: 8rpx;
}

.price-value {
  font-size: 32rpx;
  color: #f44336;
  font-weight: bold;
}

.action-btns {
  display: flex;
  gap: 16rpx;
}

.action-btn {
  padding: 12rpx 24rpx;
  font-size: 24rpx;
  border-radius: 30rpx;
  border: none;
  line-height: 1.5;
}

.action-btn.default {
  background-color: #f5f5f5;
  color: #666666;
}

.action-btn.primary {
  background-color: #007AFF;
  color: #ffffff;
}

.action-btn.cancel {
  background-color: #ffffff;
  color: #f44336;
  border: 1rpx solid #f44336;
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
  font-size: 30rpx;
  color: #999999;
  margin-bottom: 40rpx;
}

.empty-btn {
  padding: 20rpx 60rpx;
  background-color: #007AFF;
  color: #ffffff;
  font-size: 28rpx;
  border-radius: 40rpx;
  border: none;
}
</style>
