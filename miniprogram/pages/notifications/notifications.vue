<template>
  <view class="container">
    <!-- 顶部操作栏 -->
    <view class="header">
      <view class="header-left">
        <text class="header-title">消息通知</text>
        <text v-if="unreadCount > 0" class="unread-badge">{{ unreadCount }}条未读</text>
      </view>
      <view 
        v-if="notifications.length > 0 && unreadCount > 0" 
        class="mark-all-btn"
        @click="markAllAsRead"
      >
        <text>全部已读</text>
      </view>
    </view>

    <!-- 通知列表 -->
    <scroll-view 
      class="notification-list"
      scroll-y
      :refresher-enabled="true"
      :refresher-triggered="refreshing"
      @refresherrefresh="onRefresh"
      @scrolltolower="loadMore"
    >
      <!-- 空状态 -->
      <view v-if="!loading && notifications.length === 0" class="empty-state">
        <view class="empty-icon">🔔</view>
        <text class="empty-text">暂无消息通知</text>
        <text class="empty-tip">订单状态变更时会收到通知</text>
      </view>

      <!-- 通知卡片列表 -->
      <view 
        v-for="notification in notifications" 
        :key="notification.id"
        :class="['notification-card', notification.is_read ? 'read' : 'unread']"
        @click="handleNotificationClick(notification)"
      >
        <!-- 通知图标 -->
        <view :class="['notification-icon', getIconClass(notification.notification_type)]">
          <text>{{ getIcon(notification.notification_type) }}</text>
        </view>
        
        <!-- 通知内容 -->
        <view class="notification-content">
          <view class="notification-header">
            <text class="notification-title">{{ notification.title }}</text>
            <view v-if="!notification.is_read" class="unread-dot"></view>
          </view>
          <text class="notification-body">{{ notification.content }}</text>
          <text class="notification-time">{{ formatTime(notification.created_at) }}</text>
        </view>
        
        <!-- 箭头 -->
        <view v-if="notification.order" class="notification-arrow">
          <text>›</text>
        </view>
      </view>

      <!-- 加载更多 -->
      <view v-if="hasMore && notifications.length > 0" class="load-more">
        <text v-if="loadingMore">加载中...</text>
        <text v-else>上拉加载更多</text>
      </view>

      <!-- 没有更多 -->
      <view v-if="!hasMore && notifications.length > 0" class="no-more">
        <text>没有更多通知了</text>
      </view>
    </scroll-view>

    <!-- 加载中 -->
    <view v-if="loading && notifications.length === 0" class="loading-wrapper">
      <text class="loading-text">加载中...</text>
    </view>
  </view>
</template>

<script>
import { notificationApi } from '@/api'

export default {
  data() {
    return {
      notifications: [],
      loading: true,
      loadingMore: false,
      refreshing: false,
      page: 1,
      pageSize: 20,
      hasMore: true,
      unreadCount: 0
    }
  },
  onLoad() {
    this.loadNotifications()
    this.loadUnreadCount()
  },
  onShow() {
    // 每次显示页面时刷新
    this.refreshNotifications()
  },
  methods: {
    // 加载通知列表
    async loadNotifications(isLoadMore = false) {
      if (isLoadMore) {
        this.loadingMore = true
      } else {
        this.loading = true
      }
      
      try {
        const res = await notificationApi.getList({
          page: this.page,
          page_size: this.pageSize
        })
        
        // 后端返回格式: { code: 0, data: { results: [...], count: ..., unread_count: ... } }
        const data = res.data || res
        const newNotifications = data.results || []
        
        if (isLoadMore) {
          this.notifications = [...this.notifications, ...newNotifications]
        } else {
          this.notifications = newNotifications
        }
        
        // 更新未读数量
        if (data.unread_count !== undefined) {
          this.unreadCount = data.unread_count
        }
        
        // 判断是否还有更多
        this.hasMore = newNotifications.length >= this.pageSize
      } catch (error) {
        console.error('加载通知列表失败:', error)
        uni.showToast({ title: '加载失败', icon: 'none' })
      } finally {
        this.loading = false
        this.loadingMore = false
        this.refreshing = false
      }
    },
    
    // 加载未读数量
    async loadUnreadCount() {
      try {
        const res = await notificationApi.getUnreadCount()
        // 后端返回格式: { code: 0, data: { unread_count: ... } }
        const data = res.data || res
        this.unreadCount = data.unread_count || 0
      } catch (error) {
        console.error('获取未读数量失败:', error)
      }
    },
    
    // 刷新通知
    refreshNotifications() {
      this.page = 1
      this.hasMore = true
      this.loadNotifications()
      this.loadUnreadCount()
    },
    
    // 下拉刷新
    onRefresh() {
      this.refreshing = true
      this.refreshNotifications()
    },
    
    // 加载更多
    loadMore() {
      if (this.loadingMore || !this.hasMore) return
      this.page++
      this.loadNotifications(true)
    },
    
    // 点击通知
    async handleNotificationClick(notification) {
      // 标记为已读
      if (!notification.is_read) {
        try {
          await notificationApi.markAsRead([notification.id])
          notification.is_read = true
          this.unreadCount = Math.max(0, this.unreadCount - 1)
        } catch (error) {
          console.error('标记已读失败:', error)
        }
      }
      
      // 如果有关联订单，跳转到订单详情
      if (notification.order) {
        uni.navigateTo({
          url: '/pages/order/detail/detail?id=' + notification.order
        })
      }
    },
    
    // 全部标记已读
    async markAllAsRead() {
      try {
        await notificationApi.markAllAsRead()
        // 更新本地状态
        this.notifications.forEach(n => {
          n.is_read = true
        })
        this.unreadCount = 0
        uni.showToast({ title: '已全部标记为已读', icon: 'success' })
      } catch (error) {
        console.error('标记全部已读失败:', error)
        uni.showToast({ title: '操作失败', icon: 'none' })
      }
    },
    
    // 获取通知图标
    getIcon(type) {
      const icons = {
        'order_accepted': '🏃',
        'order_picked': '📦',
        'order_delivered': '🚚',
        'runner_approved': '✅',
        'runner_rejected': '❌',
        'new_order': '📋',
        'order_cancelled': '🚫',
        'cancel_request': '⚠️'
      }
      return icons[type] || '🔔'
    },
    
    // 获取图标样式类
    getIconClass(type) {
      const classes = {
        'order_accepted': 'icon-accepted',
        'order_picked': 'icon-picked',
        'order_delivered': 'icon-delivered',
        'runner_approved': 'icon-approved',
        'runner_rejected': 'icon-rejected',
        'new_order': 'icon-new',
        'order_cancelled': 'icon-cancelled',
        'cancel_request': 'icon-warning'
      }
      return classes[type] || 'icon-default'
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
      
      // 24小时内
      if (diff < 24 * 60 * 60 * 1000) {
        return Math.floor(diff / (60 * 60 * 1000)) + '小时前'
      }
      
      // 7天内
      if (diff < 7 * 24 * 60 * 60 * 1000) {
        return Math.floor(diff / (24 * 60 * 60 * 1000)) + '天前'
      }
      
      // 超过7天显示具体日期
      const year = date.getFullYear()
      const month = (date.getMonth() + 1).toString().padStart(2, '0')
      const day = date.getDate().toString().padStart(2, '0')
      const hours = date.getHours().toString().padStart(2, '0')
      const minutes = date.getMinutes().toString().padStart(2, '0')
      
      // 同一年不显示年份
      if (year === now.getFullYear()) {
        return month + '-' + day + ' ' + hours + ':' + minutes
      }
      
      return year + '-' + month + '-' + day
    }
  }
}
</script>

<style scoped>
.container {
  min-height: 100vh;
  background-color: #f5f5f5;
  display: flex;
  flex-direction: column;
}

/* 顶部操作栏 */
.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 24rpx 30rpx;
  background-color: #ffffff;
  border-bottom: 1rpx solid #f0f0f0;
}

.header-left {
  display: flex;
  align-items: center;
}

.header-title {
  font-size: 32rpx;
  font-weight: 500;
  color: #333333;
}

.unread-badge {
  font-size: 24rpx;
  color: #ffffff;
  background-color: #f44336;
  padding: 4rpx 12rpx;
  border-radius: 20rpx;
  margin-left: 16rpx;
}

.mark-all-btn {
  padding: 12rpx 24rpx;
  background-color: #f5f5f5;
  border-radius: 30rpx;
}

.mark-all-btn text {
  font-size: 26rpx;
  color: #007AFF;
}

/* 通知列表 */
.notification-list {
  flex: 1;
  height: calc(100vh - 100rpx);
}

/* 空状态 */
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 120rpx 40rpx;
}

.empty-icon {
  font-size: 80rpx;
  margin-bottom: 24rpx;
}

.empty-text {
  font-size: 32rpx;
  color: #666666;
  margin-bottom: 12rpx;
}

.empty-tip {
  font-size: 26rpx;
  color: #999999;
}

/* 通知卡片 */
.notification-card {
  display: flex;
  align-items: flex-start;
  padding: 24rpx 30rpx;
  background-color: #ffffff;
  margin-bottom: 2rpx;
}

.notification-card.unread {
  background-color: #fafafa;
}

.notification-card.read {
  background-color: #ffffff;
}

/* 通知图标 */
.notification-icon {
  width: 72rpx;
  height: 72rpx;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 20rpx;
  flex-shrink: 0;
}

.notification-icon text {
  font-size: 32rpx;
}

.icon-accepted {
  background-color: #e3f2fd;
}

.icon-picked {
  background-color: #fff3e0;
}

.icon-delivered {
  background-color: #e8f5e9;
}

.icon-approved {
  background-color: #e8f5e9;
}

.icon-rejected {
  background-color: #ffebee;
}

.icon-new {
  background-color: #e3f2fd;
}

.icon-cancelled {
  background-color: #fafafa;
}

.icon-warning {
  background-color: #fff8e1;
}

.icon-default {
  background-color: #f5f5f5;
}

/* 通知内容 */
.notification-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.notification-header {
  display: flex;
  align-items: center;
  margin-bottom: 8rpx;
}

.notification-title {
  font-size: 30rpx;
  font-weight: 500;
  color: #333333;
}

.unread-dot {
  width: 12rpx;
  height: 12rpx;
  border-radius: 50%;
  background-color: #f44336;
  margin-left: 12rpx;
}

.notification-body {
  font-size: 26rpx;
  color: #666666;
  line-height: 1.5;
  margin-bottom: 8rpx;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.notification-time {
  font-size: 24rpx;
  color: #999999;
}

/* 箭头 */
.notification-arrow {
  display: flex;
  align-items: center;
  justify-content: center;
  margin-left: 16rpx;
}

.notification-arrow text {
  font-size: 36rpx;
  color: #cccccc;
}

/* 加载更多 */
.load-more,
.no-more {
  display: flex;
  justify-content: center;
  padding: 30rpx;
}

.load-more text,
.no-more text {
  font-size: 26rpx;
  color: #999999;
}

/* 加载中 */
.loading-wrapper {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 400rpx;
}

.loading-text {
  font-size: 28rpx;
  color: #999999;
}
</style>
