<template>
  <view class="container">
    <!-- 加载中 -->
    <view v-if="loading" class="loading-wrapper">
      <text class="loading-text">加载中...</text>
    </view>

    <template v-else-if="order">
      <!-- 订单状态卡片 -->
      <view :class="['status-card', 'status-' + order.status]">
        <view class="status-icon">{{ statusIcon }}</view>
        <view class="status-info">
          <text class="status-text">{{ order.status_display }}</text>
          <text class="status-desc">{{ statusDesc }}</text>
        </view>
      </view>

      <!-- 状态流程 -->
      <view class="timeline-section">
        <view class="section-title">订单进度</view>
        <view class="timeline">
          <view 
            v-for="(step, index) in timelineSteps" 
            :key="index"
            :class="['timeline-item', step.active ? 'active' : '', step.current ? 'current' : '']"
          >
            <view class="timeline-dot"></view>
            <view class="timeline-content">
              <text class="timeline-title">{{ step.title }}</text>
              <text v-if="step.time" class="timeline-time">{{ formatTime(step.time) }}</text>
            </view>
            <view v-if="index < timelineSteps.length - 1" class="timeline-line"></view>
          </view>
        </view>
      </view>

      <!-- 配送信息 -->
      <view class="info-section">
        <view class="section-title">配送信息</view>
        <view class="info-card">
          <!-- 取件地点 -->
          <view class="info-row">
            <view class="info-icon from">取</view>
            <view class="info-content">
              <text class="info-label">取件地点</text>
              <text class="info-value">{{ stationName }}</text>
              <text v-if="stationAddress" class="info-sub">{{ stationAddress }}</text>
            </view>
          </view>
          
          <view class="info-divider"></view>
          
          <!-- 配送地点 -->
          <view class="info-row">
            <view class="info-icon to">送</view>
            <view class="info-content">
              <text class="info-label">配送地点</text>
              <text class="info-value">{{ dormitoryName }} {{ order.address_detail }}</text>
              <text v-if="dormitoryArea" class="info-sub">{{ dormitoryArea }}</text>
            </view>
          </view>
        </view>
      </view>

      <!-- 快递信息 -->
      <view class="info-section">
        <view class="section-title">快递信息</view>
        <view class="info-card">
          <view class="detail-row">
            <text class="detail-label">取件码</text>
            <text class="detail-value highlight">{{ order.pickup_code }}</text>
          </view>
          <view class="detail-row">
            <text class="detail-label">收件人</text>
            <text class="detail-value">{{ order.receiver_name }}</text>
          </view>
          <view class="detail-row">
            <text class="detail-label">包裹类型</text>
            <text class="detail-value">{{ order.package_type_display }}</text>
          </view>
          <view v-if="order.remark" class="detail-row">
            <text class="detail-label">备注</text>
            <text class="detail-value">{{ order.remark }}</text>
          </view>
        </view>
      </view>

      <!-- 跑腿员信息（配送中显示） -->
      <view v-if="showRunnerInfo" class="info-section">
        <view class="section-title">跑腿员信息</view>
        <view class="info-card runner-card">
          <view class="runner-info">
            <view class="runner-avatar">
              <image 
                v-if="runnerAvatar" 
                :src="runnerAvatar" 
                mode="aspectFill"
              />
              <text v-else class="avatar-placeholder">{{ runnerInitial }}</text>
            </view>
            <view class="runner-detail">
              <text class="runner-name">{{ runnerNickname }}</text>
              <text v-if="runnerPhone" class="runner-phone">{{ runnerPhone }}</text>
            </view>
          </view>
          <button 
            v-if="runnerPhone" 
            class="call-btn"
            @click="callRunner"
          >
            <text class="call-icon">📞</text>
            <text>联系跑腿员</text>
          </button>
        </view>
      </view>

      <!-- 费用信息 -->
      <view class="info-section">
        <view class="section-title">费用信息</view>
        <view class="info-card">
          <view class="detail-row">
            <text class="detail-label">配送费</text>
            <text class="detail-value price">¥{{ order.price }}</text>
          </view>
          <view class="detail-row">
            <text class="detail-label">跑腿员佣金</text>
            <text class="detail-value">¥{{ order.commission }}</text>
          </view>
          <view class="detail-row">
            <text class="detail-label">订单编号</text>
            <text class="detail-value">{{ order.id }}</text>
          </view>
          <view class="detail-row">
            <text class="detail-label">下单时间</text>
            <text class="detail-value">{{ formatTime(order.created_at) }}</text>
          </view>
        </view>
      </view>

      <!-- 底部操作按钮 -->
      <view class="action-section">
        <!-- 待接单状态：可取消 -->
        <button 
          v-if="order.status === 0"
          class="action-btn cancel"
          @click="handleCancel"
        >
          取消订单
        </button>
        
        <!-- 已接单状态：可申请取消 -->
        <button 
          v-if="order.status === 1"
          class="action-btn cancel"
          @click="handleRequestCancel"
        >
          申请取消
        </button>
        
        <!-- 申请取消中状态：等待跑腿员处理 -->
        <view v-if="order.status === 6" class="pending-cancel-tip">
          <text>等待跑腿员处理取消申请...</text>
        </view>
        
        <!-- 已送达状态：确认收货 -->
        <button 
          v-if="order.status === 3"
          class="action-btn primary"
          @click="handleComplete"
        >
          确认收货
        </button>
        
        <!-- 已完成状态：可评价 -->
        <button 
          v-if="order.status === 4 && !hasReviewed"
          class="action-btn primary"
          @click="goToReview"
        >
          评价订单
        </button>
        
        <!-- 已评价提示 -->
        <view v-if="order.status === 4 && hasReviewed" class="reviewed-tip">
          <text class="reviewed-icon">✓</text>
          <text>已评价</text>
        </view>
      </view>
    </template>

    <!-- 加载失败 -->
    <view v-else-if="!loading" class="error-wrapper">
      <text class="error-text">订单不存在或加载失败</text>
      <button class="retry-btn" @click="loadOrder">重新加载</button>
    </view>
  </view>
</template>

<script>
import { orderApi } from '@/api'

export default {
  data() {
    return {
      orderId: null,
      order: null,
      loading: true,
      hasReviewed: false
    }
  },
  computed: {
    // 快递站名称
    stationName() {
      return this.order && this.order.station ? this.order.station.name : ''
    },
    // 快递站地址
    stationAddress() {
      return this.order && this.order.station ? this.order.station.address : ''
    },
    // 宿舍楼名称
    dormitoryName() {
      return this.order && this.order.dormitory ? this.order.dormitory.name : ''
    },
    // 宿舍楼区域
    dormitoryArea() {
      return this.order && this.order.dormitory ? this.order.dormitory.area : ''
    },
    // 跑腿员头像
    runnerAvatar() {
      return this.order && this.order.runner ? this.order.runner.avatar : ''
    },
    // 跑腿员昵称
    runnerNickname() {
      return this.order && this.order.runner && this.order.runner.nickname 
        ? this.order.runner.nickname 
        : '跑腿员'
    },
    // 跑腿员电话
    runnerPhone() {
      return this.order && this.order.runner ? this.order.runner.phone : ''
    },
    // 跑腿员ID
    runnerId() {
      return this.order && this.order.runner ? this.order.runner.id : ''
    },
    // 状态图标
    statusIcon() {
      if (!this.order) return '📋'
      const icons = {
        0: '⏳',
        1: '🏃',
        2: '📦',
        3: '🚚',
        4: '✅',
        5: '❌',
        6: '⚠️'
      }
      return icons[this.order.status] || '📋'
    },
    // 状态描述
    statusDesc() {
      if (!this.order) return ''
      const descs = {
        0: '等待跑腿员接单',
        1: '跑腿员正在前往快递站',
        2: '跑腿员已取件，正在配送中',
        3: '快递已送达，请确认收货',
        4: '订单已完成',
        5: '订单已取消',
        6: '等待跑腿员处理取消申请'
      }
      return descs[this.order.status] || ''
    },
    // 是否显示跑腿员信息
    showRunnerInfo() {
      return this.order && this.order.runner && [1, 2, 3, 4, 6].includes(this.order.status)
    },
    // 跑腿员名字首字母
    runnerInitial() {
      const name = this.runnerNickname || '跑'
      return name.charAt(0)
    },
    // 时间线步骤
    timelineSteps() {
      if (!this.order) return []
      const status = this.order.status
      const steps = [
        { 
          title: '订单创建', 
          time: this.order.created_at,
          active: true,
          current: status === 0
        },
        { 
          title: '跑腿员接单', 
          time: this.order.accepted_at,
          active: status >= 1 && status !== 5,
          current: status === 1
        },
        { 
          title: '已取件', 
          time: this.order.picked_at,
          active: status >= 2 && status !== 5,
          current: status === 2
        },
        { 
          title: '已送达', 
          time: this.order.delivered_at,
          active: status >= 3 && status !== 5,
          current: status === 3
        },
        { 
          title: '已完成', 
          time: this.order.completed_at,
          active: status === 4,
          current: status === 4
        }
      ]
      
      // 如果订单已取消，添加取消步骤
      if (status === 5) {
        return [
          steps[0],
          { 
            title: '订单已取消', 
            time: this.order.cancelled_at,
            active: true,
            current: true
          }
        ]
      }
      
      return steps
    }
  },
  onLoad(options) {
    this.orderId = options.id
    if (this.orderId) {
      this.loadOrder()
    }
  },
  onShow() {
    // 每次显示页面时刷新订单
    if (this.orderId) {
      this.loadOrder()
    }
  },
  methods: {
    // 加载订单详情
    async loadOrder() {
      this.loading = true
      try {
        const res = await orderApi.getDetail(this.orderId)
        this.order = res.data
        // 检查是否已评价（可以通过后端返回或单独接口）
        this.hasReviewed = res.data.has_review || false
      } catch (error) {
        console.error('加载订单详情失败:', error)
        this.order = null
      } finally {
        this.loading = false
      }
    },
    
    // 格式化时间
    formatTime(timeStr) {
      if (!timeStr) return ''
      const date = new Date(timeStr)
      const year = date.getFullYear()
      const month = (date.getMonth() + 1).toString().padStart(2, '0')
      const day = date.getDate().toString().padStart(2, '0')
      const hours = date.getHours().toString().padStart(2, '0')
      const minutes = date.getMinutes().toString().padStart(2, '0')
      return year + '-' + month + '-' + day + ' ' + hours + ':' + minutes
    },
    
    // 联系跑腿员
    callRunner() {
      if (this.runnerPhone) {
        uni.makePhoneCall({
          phoneNumber: this.runnerPhone,
          fail: () => {
            uni.showToast({ title: '拨打电话失败', icon: 'none' })
          }
        })
      }
    },
    
    // 取消订单（待接单状态）
    handleCancel() {
      uni.showModal({
        title: '取消订单',
        content: '确定要取消该订单吗？取消后将全额退款。',
        success: async (res) => {
          if (res.confirm) {
            try {
              await orderApi.cancel(this.orderId)
              uni.showToast({ title: '取消成功', icon: 'success' })
              this.loadOrder()
            } catch (error) {
              console.error('取消订单失败:', error)
              uni.showToast({ title: error.message || '取消失败', icon: 'none' })
            }
          }
        }
      })
    },
    
    // 申请取消订单（已接单状态）
    handleRequestCancel() {
      uni.showModal({
        title: '申请取消',
        content: '订单已被接单，需要跑腿员同意后才能取消。确定申请取消吗？',
        success: async (res) => {
          if (res.confirm) {
            try {
              await orderApi.cancel(this.orderId)
              uni.showToast({ title: '已提交取消申请', icon: 'success' })
              this.loadOrder()
            } catch (error) {
              console.error('申请取消失败:', error)
              uni.showToast({ title: error.message || '申请失败', icon: 'none' })
            }
          }
        }
      })
    },
    
    // 确认收货
    handleComplete() {
      uni.showModal({
        title: '确认收货',
        content: '确认已收到快递？确认后将结算跑腿员佣金。',
        success: async (res) => {
          if (res.confirm) {
            try {
              await orderApi.complete(this.orderId)
              uni.showToast({ title: '确认收货成功', icon: 'success' })
              this.loadOrder()
            } catch (error) {
              console.error('确认收货失败:', error)
              uni.showToast({ title: error.message || '操作失败', icon: 'none' })
            }
          }
        }
      })
    },
    
    // 跳转评价页面
    goToReview() {
      uni.navigateTo({
        url: '/pages/review/review?order_id=' + this.orderId + '&runner_id=' + this.runnerId
      })
    }
  }
}
</script>

<style scoped>
.container {
  min-height: 100vh;
  background-color: #f5f5f5;
  padding-bottom: 120rpx;
}

/* 加载状态 */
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

/* 错误状态 */
.error-wrapper {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 400rpx;
}

.error-text {
  font-size: 28rpx;
  color: #999999;
  margin-bottom: 30rpx;
}

.retry-btn {
  padding: 16rpx 40rpx;
  background-color: #007AFF;
  color: #ffffff;
  font-size: 28rpx;
  border-radius: 30rpx;
  border: none;
}

/* 状态卡片 */
.status-card {
  display: flex;
  align-items: center;
  padding: 40rpx 30rpx;
  margin: 20rpx;
  border-radius: 16rpx;
  background: linear-gradient(135deg, #007AFF 0%, #0062cc 100%);
}

.status-card.status-0 {
  background: linear-gradient(135deg, #ff9800 0%, #f57c00 100%);
}

.status-card.status-1,
.status-card.status-2,
.status-card.status-3 {
  background: linear-gradient(135deg, #2196f3 0%, #1976d2 100%);
}

.status-card.status-4 {
  background: linear-gradient(135deg, #4caf50 0%, #388e3c 100%);
}

.status-card.status-5 {
  background: linear-gradient(135deg, #9e9e9e 0%, #757575 100%);
}

.status-card.status-6 {
  background: linear-gradient(135deg, #e91e63 0%, #c2185b 100%);
}

.status-icon {
  font-size: 60rpx;
  margin-right: 24rpx;
}

.status-info {
  display: flex;
  flex-direction: column;
}

.status-text {
  font-size: 36rpx;
  color: #ffffff;
  font-weight: bold;
}

.status-desc {
  font-size: 26rpx;
  color: rgba(255, 255, 255, 0.8);
  margin-top: 8rpx;
}

/* 时间线 */
.timeline-section {
  background-color: #ffffff;
  margin: 20rpx;
  border-radius: 16rpx;
  padding: 24rpx 30rpx;
}

.section-title {
  font-size: 30rpx;
  font-weight: 500;
  color: #333333;
  margin-bottom: 20rpx;
}

.timeline {
  padding-left: 20rpx;
}

.timeline-item {
  position: relative;
  padding-left: 40rpx;
  padding-bottom: 30rpx;
}

.timeline-item:last-child {
  padding-bottom: 0;
}

.timeline-dot {
  position: absolute;
  left: 0;
  top: 8rpx;
  width: 16rpx;
  height: 16rpx;
  border-radius: 50%;
  background-color: #e0e0e0;
}

.timeline-item.active .timeline-dot {
  background-color: #007AFF;
}

.timeline-item.current .timeline-dot {
  width: 20rpx;
  height: 20rpx;
  top: 6rpx;
  left: -2rpx;
  box-shadow: 0 0 0 4rpx rgba(0, 122, 255, 0.2);
}

.timeline-line {
  position: absolute;
  left: 7rpx;
  top: 28rpx;
  width: 2rpx;
  height: calc(100% - 20rpx);
  background-color: #e0e0e0;
}

.timeline-item.active .timeline-line {
  background-color: #007AFF;
}

.timeline-content {
  display: flex;
  flex-direction: column;
}

.timeline-title {
  font-size: 28rpx;
  color: #999999;
}

.timeline-item.active .timeline-title {
  color: #333333;
}

.timeline-item.current .timeline-title {
  color: #007AFF;
  font-weight: 500;
}

.timeline-time {
  font-size: 24rpx;
  color: #999999;
  margin-top: 4rpx;
}

/* 信息区块 */
.info-section {
  background-color: #ffffff;
  margin: 20rpx;
  border-radius: 16rpx;
  padding: 24rpx 30rpx;
}

.info-card {
  background-color: #fafafa;
  border-radius: 12rpx;
  padding: 20rpx;
}

.info-row {
  display: flex;
  align-items: flex-start;
  padding: 16rpx 0;
}

.info-icon {
  width: 48rpx;
  height: 48rpx;
  border-radius: 8rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24rpx;
  color: #ffffff;
  margin-right: 16rpx;
  flex-shrink: 0;
}

.info-icon.from {
  background-color: #007AFF;
}

.info-icon.to {
  background-color: #4caf50;
}

.info-content {
  display: flex;
  flex-direction: column;
  flex: 1;
}

.info-label {
  font-size: 24rpx;
  color: #999999;
}

.info-value {
  font-size: 28rpx;
  color: #333333;
  margin-top: 4rpx;
}

.info-sub {
  font-size: 24rpx;
  color: #999999;
  margin-top: 4rpx;
}

.info-divider {
  height: 1rpx;
  background-color: #e0e0e0;
  margin: 8rpx 0 8rpx 64rpx;
}

/* 详情行 */
.detail-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16rpx 0;
  border-bottom: 1rpx solid #f0f0f0;
}

.detail-row:last-child {
  border-bottom: none;
}

.detail-label {
  font-size: 28rpx;
  color: #666666;
}

.detail-value {
  font-size: 28rpx;
  color: #333333;
  text-align: right;
  max-width: 60%;
}

.detail-value.highlight {
  color: #007AFF;
  font-weight: 500;
}

.detail-value.price {
  color: #f44336;
  font-weight: bold;
}

/* 跑腿员卡片 */
.runner-card {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.runner-info {
  display: flex;
  align-items: center;
}

.runner-avatar {
  width: 80rpx;
  height: 80rpx;
  border-radius: 50%;
  overflow: hidden;
  background-color: #007AFF;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 20rpx;
}

.runner-avatar image {
  width: 100%;
  height: 100%;
}

.avatar-placeholder {
  font-size: 32rpx;
  color: #ffffff;
  font-weight: bold;
}

.runner-detail {
  display: flex;
  flex-direction: column;
}

.runner-name {
  font-size: 30rpx;
  color: #333333;
  font-weight: 500;
}

.runner-phone {
  font-size: 26rpx;
  color: #666666;
  margin-top: 4rpx;
}

.call-btn {
  display: flex;
  align-items: center;
  padding: 16rpx 24rpx;
  background-color: #4caf50;
  color: #ffffff;
  font-size: 26rpx;
  border-radius: 30rpx;
  border: none;
}

.call-icon {
  margin-right: 8rpx;
}

/* 底部操作 */
.action-section {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  padding: 20rpx 30rpx;
  padding-bottom: calc(20rpx + env(safe-area-inset-bottom));
  background-color: #ffffff;
  box-shadow: 0 -2rpx 10rpx rgba(0, 0, 0, 0.05);
  display: flex;
  justify-content: center;
}

.action-btn {
  flex: 1;
  height: 88rpx;
  font-size: 32rpx;
  border-radius: 44rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  border: none;
}

.action-btn.primary {
  background-color: #007AFF;
  color: #ffffff;
}

.action-btn.cancel {
  background-color: #ffffff;
  color: #f44336;
  border: 2rpx solid #f44336;
}

.pending-cancel-tip {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20rpx;
}

.pending-cancel-tip text {
  font-size: 28rpx;
  color: #ff9800;
}

.reviewed-tip {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20rpx;
}

.reviewed-tip text {
  font-size: 28rpx;
  color: #4caf50;
}

.reviewed-icon {
  margin-right: 8rpx;
}
</style>
