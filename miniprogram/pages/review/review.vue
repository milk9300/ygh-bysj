<template>
  <view class="container">
    <!-- 加载中 -->
    <view v-if="loading" class="loading-wrapper">
      <text class="loading-text">加载中...</text>
    </view>

    <template v-else>
      <!-- 订单信息卡片 -->
      <view class="order-card">
        <view class="order-header">
          <text class="order-title">订单信息</text>
          <text class="order-id">订单号：{{ orderId }}</text>
        </view>
        <view v-if="orderInfo" class="order-info">
          <view class="info-row">
            <text class="info-label">取件地点</text>
            <text class="info-value">{{ orderInfo.station_name }}</text>
          </view>
          <view class="info-row">
            <text class="info-label">配送地点</text>
            <text class="info-value">{{ orderInfo.dormitory_name }}</text>
          </view>
        </view>
      </view>

      <!-- 跑腿员信息 -->
      <view class="runner-card">
        <view class="runner-header">
          <text class="runner-title">评价跑腿员</text>
        </view>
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
          </view>
        </view>
      </view>

      <!-- 星级评分 -->
      <view class="rating-section">
        <view class="section-title">服务评分</view>
        <view class="rating-wrapper">
          <view class="stars">
            <view 
              v-for="star in 5" 
              :key="star"
              class="star"
              @click="setRating(star)"
            >
              <text :class="['star-icon', star <= rating ? 'active' : '']">★</text>
            </view>
          </view>
          <text class="rating-text">{{ ratingText }}</text>
        </view>
      </view>

      <!-- 评价内容 -->
      <view class="content-section">
        <view class="section-title">评价内容（选填）</view>
        <textarea
          v-model="content"
          class="content-input"
          placeholder="请输入您对跑腿员服务的评价..."
          :maxlength="200"
          :auto-height="false"
        />
        <view class="content-counter">
          <text>{{ content.length }}/200</text>
        </view>
      </view>

      <!-- 快捷评价标签 -->
      <view class="tags-section">
        <view class="section-title">快捷评价</view>
        <view class="tags-wrapper">
          <view 
            v-for="(tag, index) in quickTags" 
            :key="index"
            :class="['tag', selectedTags.includes(tag) ? 'active' : '']"
            @click="toggleTag(tag)"
          >
            <text>{{ tag }}</text>
          </view>
        </view>
      </view>

      <!-- 提交按钮 -->
      <view class="submit-section">
        <button 
          class="submit-btn"
          :disabled="!canSubmit || submitting"
          @click="submitReview"
        >
          {{ submitting ? '提交中...' : '提交评价' }}
        </button>
      </view>
    </template>
  </view>
</template>

<script>
import { reviewApi, orderApi } from '@/api'

export default {
  data() {
    return {
      orderId: null,
      runnerId: null,
      orderInfo: null,
      loading: true,
      submitting: false,
      rating: 5,
      content: '',
      selectedTags: [],
      quickTags: [
        '配送迅速',
        '服务态度好',
        '包裹完好',
        '准时送达',
        '沟通顺畅',
        '非常满意'
      ]
    }
  },
  computed: {
    // 跑腿员头像
    runnerAvatar() {
      return this.orderInfo && this.orderInfo.runner_avatar ? this.orderInfo.runner_avatar : ''
    },
    // 跑腿员昵称
    runnerNickname() {
      return this.orderInfo && this.orderInfo.runner_nickname 
        ? this.orderInfo.runner_nickname 
        : '跑腿员'
    },
    // 跑腿员名字首字母
    runnerInitial() {
      const name = this.runnerNickname || '跑'
      return name.charAt(0)
    },
    // 评分文字
    ratingText() {
      const texts = {
        1: '非常差',
        2: '较差',
        3: '一般',
        4: '满意',
        5: '非常满意'
      }
      return texts[this.rating] || ''
    },
    // 是否可以提交
    canSubmit() {
      return this.rating >= 1 && this.rating <= 5
    }
  },
  onLoad(options) {
    this.orderId = options.order_id
    this.runnerId = options.runner_id
    if (this.orderId) {
      this.loadOrderInfo()
    } else {
      this.loading = false
      uni.showToast({ title: '参数错误', icon: 'none' })
    }
  },
  methods: {
    // 加载订单信息
    async loadOrderInfo() {
      this.loading = true
      try {
        const res = await orderApi.getDetail(this.orderId)
        const order = res.data
        this.orderInfo = {
          station_name: order.station ? order.station.name : '',
          dormitory_name: order.dormitory ? order.dormitory.name : '',
          runner_avatar: order.runner ? order.runner.avatar : '',
          runner_nickname: order.runner ? order.runner.nickname : '跑腿员'
        }
        // 更新 runnerId（如果从订单获取）
        if (order.runner && order.runner.id) {
          this.runnerId = order.runner.id
        }
      } catch (error) {
        console.error('加载订单信息失败:', error)
        uni.showToast({ title: '加载失败', icon: 'none' })
      } finally {
        this.loading = false
      }
    },
    
    // 设置评分
    setRating(star) {
      this.rating = star
    },
    
    // 切换标签
    toggleTag(tag) {
      const index = this.selectedTags.indexOf(tag)
      if (index > -1) {
        this.selectedTags.splice(index, 1)
      } else {
        this.selectedTags.push(tag)
      }
      // 将选中的标签添加到评价内容
      this.updateContentWithTags()
    },
    
    // 更新评价内容（添加标签）
    updateContentWithTags() {
      // 如果用户没有手动输入内容，则用标签填充
      if (this.selectedTags.length > 0) {
        const tagContent = this.selectedTags.join('，')
        // 只有当内容为空或只包含之前的标签时才更新
        if (!this.content || this.isContentOnlyTags()) {
          this.content = tagContent
        }
      }
    },
    
    // 检查内容是否只包含标签
    isContentOnlyTags() {
      const currentTags = this.selectedTags.join('，')
      return this.content === currentTags || this.quickTags.some(tag => this.content === tag)
    },
    
    // 提交评价
    async submitReview() {
      if (!this.canSubmit) {
        uni.showToast({ title: '请选择评分', icon: 'none' })
        return
      }
      
      if (this.rating < 1 || this.rating > 5) {
        uni.showToast({ title: '评分必须在1-5之间', icon: 'none' })
        return
      }
      
      this.submitting = true
      try {
        await reviewApi.create({
          order_id: parseInt(this.orderId),
          rating: this.rating,
          content: this.content.trim()
        })
        
        uni.showToast({ 
          title: '评价成功', 
          icon: 'success',
          duration: 1500
        })
        
        // 延迟返回上一页
        setTimeout(() => {
          uni.navigateBack()
        }, 1500)
      } catch (error) {
        console.error('提交评价失败:', error)
        uni.showToast({ 
          title: error.message || '提交失败', 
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
  padding: 20rpx;
  padding-bottom: 140rpx;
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

/* 订单卡片 */
.order-card {
  background-color: #ffffff;
  border-radius: 16rpx;
  padding: 24rpx;
  margin-bottom: 20rpx;
}

.order-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16rpx;
  padding-bottom: 16rpx;
  border-bottom: 1rpx solid #f0f0f0;
}

.order-title {
  font-size: 30rpx;
  font-weight: 500;
  color: #333333;
}

.order-id {
  font-size: 24rpx;
  color: #999999;
}

.order-info {
  padding: 8rpx 0;
}

.info-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8rpx 0;
}

.info-label {
  font-size: 26rpx;
  color: #666666;
}

.info-value {
  font-size: 26rpx;
  color: #333333;
}

/* 跑腿员卡片 */
.runner-card {
  background-color: #ffffff;
  border-radius: 16rpx;
  padding: 24rpx;
  margin-bottom: 20rpx;
}

.runner-header {
  margin-bottom: 16rpx;
}

.runner-title {
  font-size: 30rpx;
  font-weight: 500;
  color: #333333;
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

/* 评分区域 */
.rating-section {
  background-color: #ffffff;
  border-radius: 16rpx;
  padding: 24rpx;
  margin-bottom: 20rpx;
}

.section-title {
  font-size: 30rpx;
  font-weight: 500;
  color: #333333;
  margin-bottom: 20rpx;
}

.rating-wrapper {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 20rpx 0;
}

.stars {
  display: flex;
  gap: 20rpx;
}

.star {
  padding: 10rpx;
}

.star-icon {
  font-size: 60rpx;
  color: #e0e0e0;
  transition: color 0.2s, transform 0.2s;
}

.star-icon.active {
  color: #ffc107;
  transform: scale(1.1);
}

.rating-text {
  font-size: 28rpx;
  color: #666666;
  margin-top: 16rpx;
}

/* 评价内容区域 */
.content-section {
  background-color: #ffffff;
  border-radius: 16rpx;
  padding: 24rpx;
  margin-bottom: 20rpx;
}

.content-input {
  width: 100%;
  height: 200rpx;
  padding: 20rpx;
  font-size: 28rpx;
  color: #333333;
  background-color: #f8f8f8;
  border-radius: 12rpx;
  box-sizing: border-box;
}

.content-counter {
  display: flex;
  justify-content: flex-end;
  margin-top: 12rpx;
}

.content-counter text {
  font-size: 24rpx;
  color: #999999;
}

/* 快捷标签区域 */
.tags-section {
  background-color: #ffffff;
  border-radius: 16rpx;
  padding: 24rpx;
  margin-bottom: 20rpx;
}

.tags-wrapper {
  display: flex;
  flex-wrap: wrap;
  gap: 16rpx;
}

.tag {
  padding: 12rpx 24rpx;
  background-color: #f5f5f5;
  border-radius: 30rpx;
  border: 2rpx solid transparent;
  transition: all 0.2s;
}

.tag text {
  font-size: 26rpx;
  color: #666666;
}

.tag.active {
  background-color: #e3f2fd;
  border-color: #007AFF;
}

.tag.active text {
  color: #007AFF;
}

/* 提交按钮区域 */
.submit-section {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  padding: 20rpx 30rpx;
  padding-bottom: calc(20rpx + env(safe-area-inset-bottom));
  background-color: #ffffff;
  box-shadow: 0 -2rpx 10rpx rgba(0, 0, 0, 0.05);
}

.submit-btn {
  width: 100%;
  height: 88rpx;
  background-color: #007AFF;
  color: #ffffff;
  font-size: 32rpx;
  border-radius: 44rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  border: none;
}

.submit-btn[disabled] {
  background-color: #cccccc;
  color: #ffffff;
}
</style>
