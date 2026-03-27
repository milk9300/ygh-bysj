<template>
  <view class="container">
    <!-- 加载中 -->
    <view v-if="loading" class="loading-wrapper">
      <text class="loading-text">加载中...</text>
    </view>

    <!-- 已是跑腿员 -->
    <view v-else-if="isRunner" class="status-card success">
      <view class="status-icon">✅</view>
      <text class="status-title">您已是跑腿员</text>
      <text class="status-desc">可以前往订单大厅接单赚取佣金</text>
      <button class="action-btn primary" @click="goToHall">去接单</button>
    </view>

    <!-- 申请状态展示 -->
    <view v-else-if="application" class="status-card" :class="applicationStatusClass">
      <view class="status-icon">{{ applicationStatusIcon }}</view>
      <text class="status-title">{{ applicationStatusTitle }}</text>
      <text class="status-desc">{{ applicationStatusDesc }}</text>
      
      <!-- 申请详情 -->
      <view class="application-detail">
        <view class="detail-row">
          <text class="detail-label">申请时间</text>
          <text class="detail-value">{{ formatTime(application.created_at) }}</text>
        </view>
        <view class="detail-row">
          <text class="detail-label">真实姓名</text>
          <text class="detail-value">{{ application.real_name }}</text>
        </view>
        <view class="detail-row">
          <text class="detail-label">学号</text>
          <text class="detail-value">{{ application.student_id }}</text>
        </view>
        <view v-if="application.status === 2 && application.reject_reason" class="detail-row">
          <text class="detail-label">拒绝原因</text>
          <text class="detail-value reject">{{ application.reject_reason }}</text>
        </view>
      </view>

      <!-- 重新申请按钮（仅拒绝状态显示） -->
      <button 
        v-if="application.status === 2" 
        class="action-btn primary"
        @click="resetForm"
      >
        重新申请
      </button>
    </view>

    <!-- 申请表单 -->
    <view v-else class="form-container">
      <!-- 表单说明 -->
      <view class="form-header">
        <view class="header-icon">🏃</view>
        <text class="header-title">申请成为跑腿员</text>
        <text class="header-desc">成为跑腿员后，您可以接取订单赚取佣金</text>
      </view>

      <!-- 表单内容 -->
      <view class="form-card">
        <!-- 真实姓名 -->
        <view class="form-item">
          <text class="form-label">真实姓名 <text class="required">*</text></text>
          <input 
            v-model="formData.real_name"
            class="form-input"
            placeholder="请输入真实姓名"
            maxlength="20"
          />
        </view>

        <!-- 学号 -->
        <view class="form-item">
          <text class="form-label">学号 <text class="required">*</text></text>
          <input 
            v-model="formData.student_id"
            class="form-input"
            placeholder="请输入学号"
            maxlength="20"
          />
        </view>

        <!-- 联系电话 -->
        <view class="form-item">
          <text class="form-label">联系电话 <text class="required">*</text></text>
          <input 
            v-model="formData.phone"
            class="form-input"
            type="number"
            placeholder="请输入联系电话"
            maxlength="11"
          />
        </view>

        <!-- 学生证照片 -->
        <view class="form-item">
          <text class="form-label">学生证照片 <text class="required">*</text></text>
          <text class="form-tip">请上传学生证正面照片，用于身份验证</text>
          
          <view class="upload-area" @click="chooseImage">
            <template v-if="formData.id_card_image">
              <image 
                :src="formData.id_card_image" 
                class="preview-image"
                mode="aspectFill"
              />
              <view class="preview-mask">
                <text class="preview-text">点击更换</text>
              </view>
            </template>
            <template v-else>
              <view class="upload-icon">📷</view>
              <text class="upload-text">点击上传照片</text>
            </template>
          </view>
        </view>
      </view>

      <!-- 协议 -->
      <view class="agreement">
        <view 
          class="checkbox" 
          :class="{ checked: agreed }"
          @click="agreed = !agreed"
        >
          <text v-if="agreed" class="check-icon">✓</text>
        </view>
        <text class="agreement-text">
          我已阅读并同意
          <text class="link" @click.stop="showAgreement">《跑腿员服务协议》</text>
        </text>
      </view>

      <!-- 提交按钮 -->
      <button 
        class="submit-btn"
        :disabled="!canSubmit || submitting"
        @click="handleSubmit"
      >
        {{ submitting ? '提交中...' : '提交申请' }}
      </button>
    </view>
  </view>
</template>

<script>
import { userApi } from '@/api'
import { checkFaceBindingRequired } from '@/utils'

export default {
  data() {
    return {
      loading: true,
      submitting: false,
      isRunner: false,
      application: null,
      faceChecked: false,
      formData: {
        real_name: '',
        student_id: '',
        phone: '',
        id_card_image: ''
      },
      agreed: false
    }
  },
  computed: {
    // 是否可以提交
    canSubmit() {
      return (
        this.formData.real_name.trim() &&
        this.formData.student_id.trim() &&
        this.formData.phone.trim() &&
        this.formData.id_card_image &&
        this.agreed
      )
    },
    // 申请状态样式类
    applicationStatusClass() {
      if (!this.application) return ''
      const statusMap = {
        0: 'pending',
        1: 'success',
        2: 'rejected'
      }
      return statusMap[this.application.status] || ''
    },
    // 申请状态图标
    applicationStatusIcon() {
      if (!this.application) return ''
      const iconMap = {
        0: '⏳',
        1: '✅',
        2: '❌'
      }
      return iconMap[this.application.status] || ''
    },
    // 申请状态标题
    applicationStatusTitle() {
      if (!this.application) return ''
      const titleMap = {
        0: '审核中',
        1: '审核通过',
        2: '审核未通过'
      }
      return titleMap[this.application.status] || ''
    },
    // 申请状态描述
    applicationStatusDesc() {
      if (!this.application) return ''
      const descMap = {
        0: '您的申请正在审核中，请耐心等待',
        1: '恭喜您已成为跑腿员，可以开始接单了',
        2: '很抱歉，您的申请未通过审核'
      }
      return descMap[this.application.status] || ''
    }
  },
  onLoad() {
    this.checkFaceAndInit()
  },
  onShow() {
    // 每次显示页面时检查状态
    // 如果之前未通过人脸检查，重新检查
    if (!this.faceChecked) {
      this.checkFaceAndInit()
    } else {
      this.checkStatus()
    }
  },
  methods: {
    // 检查人脸绑定状态并初始化
    async checkFaceAndInit() {
      const result = await checkFaceBindingRequired({
        title: '需要绑定人脸',
        content: '申请成为跑腿员需要先绑定人脸，是否前往绑定？'
      })
      
      if (result.hasFace) {
        // 已绑定人脸，正常初始化
        this.faceChecked = true
        this.checkStatus()
      } else if (result.navigated) {
        // 用户选择去绑定，不做任何操作，等待 onShow 重新检查
      } else {
        // 用户取消，返回上一页
        uni.navigateBack()
      }
    },

    // 检查申请状态
    async checkStatus() {
      this.loading = true
      try {
        // 先检查是否已是跑腿员
        const profile = await userApi.getProfile()
        if (profile.role >= 1) {
          this.isRunner = true
          this.loading = false
          return
        }

        // 获取申请状态
        const res = await userApi.getRunnerApplicationStatus()
        if (res && res.id) {
          this.application = res
          // 如果审核通过，更新跑腿员状态
          if (res.status === 1) {
            this.isRunner = true
          }
        } else {
          this.application = null
        }
      } catch (error) {
        // 404 表示没有申请记录
        if (error.status !== 404) {
          console.error('获取申请状态失败:', error)
        }
        this.application = null
      } finally {
        this.loading = false
      }
    },

    // 选择图片
    chooseImage() {
      uni.chooseImage({
        count: 1,
        sizeType: ['compressed'],
        sourceType: ['album', 'camera'],
        success: async (res) => {
          const tempFilePath = res.tempFilePaths[0]
          
          // 显示上传中提示
          uni.showLoading({ title: '上传中...', mask: true })
          
          try {
            // 上传图片到服务器
            const uploadRes = await userApi.uploadImage(tempFilePath)
            // 使用服务器返回的 URL
            this.formData.id_card_image = uploadRes.data.url
            uni.hideLoading()
            uni.showToast({ title: '上传成功', icon: 'success' })
          } catch (error) {
            uni.hideLoading()
            console.error('图片上传失败:', error)
            uni.showToast({ title: error.message || '上传失败', icon: 'none' })
          }
        }
      })
    },

    // 提交申请
    async handleSubmit() {
      if (!this.canSubmit || this.submitting) return

      // 验证手机号格式
      if (!/^1[3-9]\d{9}$/.test(this.formData.phone)) {
        uni.showToast({ title: '请输入正确的手机号', icon: 'none' })
        return
      }

      this.submitting = true
      try {
        await userApi.applyRunner(this.formData)
        uni.showToast({ title: '申请提交成功', icon: 'success' })
        // 重新检查状态
        this.checkStatus()
      } catch (error) {
        console.error('提交申请失败:', error)
        uni.showToast({ title: error.message || '提交失败', icon: 'none' })
      } finally {
        this.submitting = false
      }
    },

    // 重置表单（重新申请）
    resetForm() {
      this.application = null
      this.formData = {
        real_name: '',
        student_id: '',
        phone: '',
        id_card_image: ''
      }
      this.agreed = false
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
      return `${year}-${month}-${day} ${hours}:${minutes}`
    },

    // 显示协议
    showAgreement() {
      uni.showModal({
        title: '跑腿员服务协议',
        content: '1. 跑腿员需遵守平台规则，按时完成配送任务。\n\n2. 跑腿员需保护用户隐私，不得泄露用户信息。\n\n3. 跑腿员需妥善保管快递，如有损坏需承担相应责任。\n\n4. 平台有权根据跑腿员表现调整其接单权限。\n\n5. 佣金将在订单完成后自动结算到钱包。',
        showCancel: false,
        confirmText: '我知道了'
      })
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
  min-height: 100vh;
  background-color: #f5f5f5;
  padding-bottom: env(safe-area-inset-bottom);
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

/* 状态卡片 */
.status-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  background-color: #ffffff;
  margin: 20rpx;
  padding: 60rpx 30rpx;
  border-radius: 16rpx;
}

.status-card.pending {
  border-top: 8rpx solid #ff9800;
}

.status-card.success {
  border-top: 8rpx solid #4caf50;
}

.status-card.rejected {
  border-top: 8rpx solid #f44336;
}

.status-icon {
  font-size: 80rpx;
  margin-bottom: 20rpx;
}

.status-title {
  font-size: 36rpx;
  font-weight: bold;
  color: #333333;
  margin-bottom: 10rpx;
}

.status-desc {
  font-size: 28rpx;
  color: #666666;
  text-align: center;
}

/* 申请详情 */
.application-detail {
  width: 100%;
  margin-top: 40rpx;
  padding: 20rpx;
  background-color: #f8f9fa;
  border-radius: 12rpx;
}

.detail-row {
  display: flex;
  justify-content: space-between;
  padding: 16rpx 0;
  border-bottom: 1rpx solid #e0e0e0;
}

.detail-row:last-child {
  border-bottom: none;
}

.detail-label {
  font-size: 26rpx;
  color: #666666;
}

.detail-value {
  font-size: 26rpx;
  color: #333333;
}

.detail-value.reject {
  color: #f44336;
}

/* 表单容器 */
.form-container {
  padding: 20rpx;
}

/* 表单头部 */
.form-header {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 40rpx 20rpx;
  background-color: #ffffff;
  border-radius: 16rpx;
  margin-bottom: 20rpx;
}

.header-icon {
  font-size: 80rpx;
  margin-bottom: 20rpx;
}

.header-title {
  font-size: 36rpx;
  font-weight: bold;
  color: #333333;
  margin-bottom: 10rpx;
}

.header-desc {
  font-size: 26rpx;
  color: #666666;
}

/* 表单卡片 */
.form-card {
  background-color: #ffffff;
  border-radius: 16rpx;
  padding: 20rpx 24rpx;
}

.form-item {
  padding: 20rpx 0;
  border-bottom: 1rpx solid #f0f0f0;
}

.form-item:last-child {
  border-bottom: none;
}

.form-label {
  font-size: 28rpx;
  color: #333333;
  margin-bottom: 16rpx;
  display: block;
}

.required {
  color: #f44336;
}

.form-input {
  width: 100%;
  height: 80rpx;
  padding: 0 20rpx;
  background-color: #f8f9fa;
  border-radius: 8rpx;
  font-size: 28rpx;
}

.form-tip {
  font-size: 24rpx;
  color: #999999;
  margin-bottom: 16rpx;
  display: block;
}

/* 上传区域 */
.upload-area {
  position: relative;
  width: 100%;
  height: 300rpx;
  background-color: #f8f9fa;
  border: 2rpx dashed #d0d0d0;
  border-radius: 12rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  overflow: hidden;
}

.upload-icon {
  font-size: 60rpx;
  margin-bottom: 16rpx;
}

.upload-text {
  font-size: 26rpx;
  color: #999999;
}

.preview-image {
  width: 100%;
  height: 100%;
}

.preview-mask {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: rgba(0, 0, 0, 0.3);
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0;
  transition: opacity 0.2s;
}

.upload-area:active .preview-mask {
  opacity: 1;
}

.preview-text {
  font-size: 28rpx;
  color: #ffffff;
}

/* 协议 */
.agreement {
  display: flex;
  align-items: center;
  padding: 30rpx 10rpx;
}

.checkbox {
  width: 36rpx;
  height: 36rpx;
  border: 2rpx solid #d0d0d0;
  border-radius: 6rpx;
  margin-right: 16rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.checkbox.checked {
  background-color: #007AFF;
  border-color: #007AFF;
}

.check-icon {
  font-size: 24rpx;
  color: #ffffff;
}

.agreement-text {
  font-size: 26rpx;
  color: #666666;
}

.link {
  color: #007AFF;
}

/* 提交按钮 */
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
}

/* 操作按钮 */
.action-btn {
  margin-top: 40rpx;
  padding: 24rpx 80rpx;
  font-size: 30rpx;
  border-radius: 40rpx;
  border: none;
}

.action-btn.primary {
  background-color: #007AFF;
  color: #ffffff;
}
</style>
