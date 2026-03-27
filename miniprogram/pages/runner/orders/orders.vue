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
            <view v-if="tab.count > 0" class="tab-badge">{{ tab.count }}</view>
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

        <!-- 配送信息 -->
        <view class="card-content">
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

          <!-- 快递信息 -->
          <view class="package-info">
            <view class="info-item">
              <text class="info-label">取件码</text>
              <text class="info-value highlight">{{ order.pickup_code }}</text>
            </view>
            <view class="info-item">
              <text class="info-label">收件人</text>
              <text class="info-value">{{ order.receiver_name }}</text>
            </view>
          </view>

          <!-- 备注 -->
          <view v-if="order.remark" class="remark-info">
            <text class="remark-label">备注：</text>
            <text class="remark-text">{{ order.remark }}</text>
          </view>
        </view>

        <!-- 卡片底部 -->
        <view class="card-footer">
          <view class="commission-info">
            <text class="commission-label">佣金</text>
            <text class="commission-value">¥{{ order.commission }}</text>
          </view>
          
          <!-- 操作按钮 -->
          <view class="action-btns">
            <!-- 已接单状态：显示取件按钮 -->
            <button 
              v-if="Number(order.status) === 1"
              class="action-btn primary"
              @click="handlePickup(order)"
            >
              确认取件
            </button>
            
            <!-- 已取件状态：显示送达按钮 -->
            <button 
              v-if="Number(order.status) === 2"
              class="action-btn primary"
              @click="handleDeliver(order)"
            >
              确认送达
            </button>
            
            <!-- 申请取消中状态：显示处理按钮 -->
            <template v-if="Number(order.status) === 6">
              <button 
                class="action-btn reject"
                @click="handleCancelRequest(order, false)"
              >
                拒绝取消
              </button>
              <button 
                class="action-btn agree"
                @click="handleCancelRequest(order, true)"
              >
                同意取消
              </button>
            </template>
            
            <!-- 联系用户按钮 -->
            <button 
              v-if="order.user_phone && [1, 2, 6].includes(Number(order.status))"
              class="action-btn contact"
              @click="callUser(order)"
            >
              联系用户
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
        <text class="empty-text">暂无配送订单</text>
        <button class="empty-btn" @click="goToHall">去接单</button>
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
        { label: '全部', value: '', count: 0 },
        { label: '待取件', value: 1, count: 0 },
        { label: '配送中', value: 2, count: 0 },
        { label: '待确认', value: 3, count: 0 },
        { label: '待处理', value: 6, count: 0 },
        { label: '已完成', value: 4, count: 0 }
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
    this.loadOrders(true)
    this.loadStatusCounts()
  },
  onShow() {
    // 每次显示页面时刷新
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
          params.status = this.currentStatus
        }
        
        const res = await orderApi.getRunnerOrders(params)
        // 后端返回格式: { code: 0, data: { results: [...], count: ... } }
        const data = res.data || res
        const list = data.results || []
        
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

    // 加载各状态订单数量
    async loadStatusCounts() {
      try {
        const res = await orderApi.getRunnerOrders({ stats: true })
        // 后端返回格式: { code: 0, data: { stats: {...}, results: [...] } }
        const data = res.data || res
        if (data.stats) {
          // 更新进行中订单数量到对应 tab
          // stats 包含: in_progress, today_completed, today_income
          // 这里暂时不更新 tab 的 count，因为后端没有返回各状态的数量
        }
      } catch (error) {
        console.error('加载状态统计失败:', error)
      }
    },

    // 刷新订单列表
    refreshOrders() {
      this.page = 1
      this.hasMore = true
      this.loadOrders(true)
      this.loadStatusCounts()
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
      this.page = 1
      this.hasMore = true
      this.loadOrders(true)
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

    // 确认取件
    handlePickup(order) {
      uni.showModal({
        title: '确认取件',
        content: `确认已在 ${order.station_name} 取到快递？`,
        success: async (res) => {
          if (res.confirm) {
            try {
              await orderApi.pickup(order.id)
              uni.showToast({ title: '取件成功', icon: 'success' })
              this.refreshOrders()
            } catch (error) {
              console.error('取件失败:', error)
              uni.showToast({ title: error.message || '操作失败', icon: 'none' })
            }
          }
        }
      })
    },

    // 确认送达
    handleDeliver(order) {
      uni.showModal({
        title: '确认送达',
        content: `确认已将快递送达 ${order.dormitory_name} ${order.address_detail}？`,
        success: async (res) => {
          if (res.confirm) {
            try {
              await orderApi.deliver(order.id)
              uni.showToast({ title: '送达成功，等待用户确认收货', icon: 'success' })
              this.refreshOrders()
            } catch (error) {
              console.error('送达失败:', error)
              uni.showToast({ title: error.message || '操作失败', icon: 'none' })
            }
          }
        }
      })
    },

    // 处理取消申请
    handleCancelRequest(order, agree) {
      const title = agree ? '同意取消' : '拒绝取消'
      const content = agree 
        ? '同意取消后，订单将被取消，费用将退还给用户。确定同意吗？'
        : '拒绝取消后，请继续完成配送。确定拒绝吗？'
      
      uni.showModal({
        title,
        content,
        success: async (res) => {
          if (res.confirm) {
            try {
              await orderApi.handleCancelRequest(order.id, agree)
              const msg = agree ? '已同意取消' : '已拒绝取消'
              uni.showToast({ title: msg, icon: 'success' })
              this.refreshOrders()
            } catch (error) {
              console.error('处理取消申请失败:', error)
              uni.showToast({ title: error.message || '操作失败', icon: 'none' })
            }
          }
        }
      })
    },

    // 联系用户
    callUser(order) {
      if (order.user_phone) {
        uni.makePhoneCall({
          phoneNumber: order.user_phone,
          fail: () => {
            uni.showToast({ title: '拨打电话失败', icon: 'none' })
          }
        })
      } else {
        uni.showToast({ title: '用户未留联系方式', icon: 'none' })
      }
    },

    // 跳转订单大厅
    goToHall() {
      uni.switchTab({
        url: '/pages/hall/hall'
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
  padding: 0 10rpx;
}

.tab-item {
  position: relative;
  padding: 24rpx 24rpx;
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

.tab-badge {
  position: absolute;
  top: 12rpx;
  right: 8rpx;
  min-width: 32rpx;
  height: 32rpx;
  padding: 0 8rpx;
  background-color: #f44336;
  color: #ffffff;
  font-size: 20rpx;
  border-radius: 16rpx;
  display: flex;
  align-items: center;
  justify-content: center;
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
  box-shadow: 0 2rpx 10rpx rgba(0, 0, 0, 0.05);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20rpx 24rpx;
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

.order-status.status-1 {
  background-color: #e3f2fd;
  color: #2196f3;
}

.order-status.status-2 {
  background-color: #fff3e0;
  color: #ff9800;
}

.order-status.status-3 {
  background-color: #e8f5e9;
  color: #4caf50;
}

.order-status.status-4 {
  background-color: #f5f5f5;
  color: #666666;
}

.order-status.status-6 {
  background-color: #fce4ec;
  color: #e91e63;
}

.card-content {
  padding: 20rpx 24rpx;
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
  color: #666666;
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

/* 快递信息 */
.package-info {
  display: flex;
  gap: 30rpx;
  padding: 16rpx 20rpx;
  background-color: #f8f9fa;
  border-radius: 8rpx;
}

.info-item {
  display: flex;
  align-items: center;
}

.info-label {
  font-size: 26rpx;
  color: #666666;
  margin-right: 8rpx;
}

.info-value {
  font-size: 26rpx;
  color: #333333;
}

.info-value.highlight {
  color: #007AFF;
  font-weight: bold;
}

/* 备注 */
.remark-info {
  display: flex;
  margin-top: 16rpx;
  padding: 12rpx 16rpx;
  background-color: #fffde7;
  border-radius: 8rpx;
}

.remark-label {
  font-size: 24rpx;
  color: #ff9800;
  flex-shrink: 0;
}

.remark-text {
  font-size: 24rpx;
  color: #666666;
  flex: 1;
}

/* 卡片底部 */
.card-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16rpx 24rpx;
  border-top: 1rpx solid #f5f5f5;
  background-color: #fafafa;
}

.commission-info {
  display: flex;
  align-items: baseline;
}

.commission-label {
  font-size: 24rpx;
  color: #999999;
  margin-right: 8rpx;
}

.commission-value {
  font-size: 32rpx;
  color: #f44336;
  font-weight: bold;
}

.action-btns {
  display: flex;
  gap: 16rpx;
}

.action-btn {
  padding: 14rpx 28rpx;
  font-size: 26rpx;
  border-radius: 30rpx;
  border: none;
  line-height: 1.5;
}

.action-btn.primary {
  background-color: #007AFF;
  color: #ffffff;
}

.action-btn.agree {
  background-color: #4caf50;
  color: #ffffff;
}

.action-btn.reject {
  background-color: #ffffff;
  color: #f44336;
  border: 1rpx solid #f44336;
}

.action-btn.contact {
  background-color: #f5f5f5;
  color: #666666;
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
