<template>
  <view class="container">
    <!-- 页面标题 -->
    <view class="header">
      <text class="title">人脸识别设置</text>
      <text class="subtitle">绑定人脸后可使用人脸识别快速登录</text>
    </view>

    <!-- 当前状态 -->
    <view class="status-card">
      <view class="status-icon">
        <text v-if="hasFace">✅</text>
        <text v-else>👤</text>
      </view>
      <view class="status-info">
        <text class="status-title">{{ hasFace ? '已绑定人脸' : '未绑定人脸' }}</text>
        <text class="status-desc" v-if="hasFace">绑定时间：{{ formatTime(faceInfo.created_at) }}</text>
        <text class="status-desc" v-else>绑定后可使用人脸识别登录</text>
      </view>
    </view>

    <!-- 人脸预览 -->
    <view class="face-preview" v-if="previewImage || (hasFace && faceInfo.face_image)">
      <image 
        :src="previewImage || getFullUrl(faceInfo.face_image)" 
        mode="aspectFill"
        class="face-image"
      />
      <text class="preview-tip" v-if="previewImage">预览图片（点击下方按钮确认绑定）</text>
    </view>

    <!-- 操作按钮 -->
    <view class="action-section">
      <!-- 选择/更换照片 -->
      <button class="action-btn primary" @click="handleChooseImage" :disabled="loading">
        <text>{{ hasFace ? '更换人脸照片' : '选择人脸照片' }}</text>
      </button>

      <!-- 确认绑定（有预览图时显示） -->
      <button 
        class="action-btn confirm" 
        v-if="previewImage" 
        @click="handleRegister"
        :loading="loading"
        :disabled="loading"
      >
        <text>确认绑定</text>
      </button>

      <!-- 删除绑定 -->
      <button 
        class="action-btn danger" 
        v-if="hasFace && !previewImage" 
        @click="handleDelete"
        :disabled="loading"
      >
        <text>删除人脸绑定</text>
      </button>

      <!-- 取消预览 -->
      <button 
        class="action-btn cancel" 
        v-if="previewImage" 
        @click="cancelPreview"
      >
        <text>取消</text>
      </button>
    </view>

    <!-- 使用说明 -->
    <view class="tips-section">
      <text class="tips-title">使用说明</text>
      <view class="tips-list">
        <text class="tip-item">1. 请确保照片中只有一张人脸</text>
        <text class="tip-item">2. 请正对摄像头，保持光线充足</text>
        <text class="tip-item">3. 避免佩戴墨镜、口罩等遮挡物</text>
        <text class="tip-item">4. 建议使用正面免冠照片</text>
      </view>
    </view>
  </view>
</template>

<script>
import { faceApi, request } from '@/api'

export default {
  data() {
    return {
      loading: false,
      hasFace: false,
      faceInfo: null,
      previewImage: '', // 待绑定的预览图片（本地路径）
      tempFilePath: '', // 临时文件路径
    }
  },
  onLoad() {
    this.loadFaceStatus()
  },
  methods: {
    // 加载人脸绑定状态
    async loadFaceStatus() {
      try {
        const res = await faceApi.getStatus()
        if (res.code === 0) {
          this.hasFace = res.data.has_face
          this.faceInfo = res.data
        }
      } catch (error) {
        console.error('获取人脸状态失败:', error)
      }
    },

    // 选择图片
    async handleChooseImage() {
      try {
        const res = await this.chooseImage()
        this.tempFilePath = res.tempFilePaths[0]
        this.previewImage = this.tempFilePath
      } catch (error) {
        if (!error.message || !error.message.includes('cancel')) {
          uni.showToast({ title: '选择图片失败', icon: 'none' })
        }
      }
    },

    // 确认注册人脸
    async handleRegister() {
      if (!this.tempFilePath) {
        uni.showToast({ title: '请先选择照片', icon: 'none' })
        return
      }

      this.loading = true
      uni.showLoading({ title: '正在识别...' })

      try {
        // 上传图片
        const uploadRes = await faceApi.uploadFaceImage(this.tempFilePath)
        const faceImagePath = uploadRes.url

        // 注册人脸
        const res = await faceApi.register(faceImagePath)

        uni.hideLoading()

        if (res.code === 0) {
          uni.showToast({ title: '绑定成功', icon: 'success' })
          this.previewImage = ''
          this.tempFilePath = ''
          this.loadFaceStatus()
        } else {
          throw new Error(res.message || '绑定失败')
        }
      } catch (error) {
        uni.hideLoading()
        uni.showToast({ 
          title: error.message || '绑定失败', 
          icon: 'none',
          duration: 3000
        })
      } finally {
        this.loading = false
      }
    },

    // 删除人脸绑定
    handleDelete() {
      uni.showModal({
        title: '确认删除',
        content: '删除后将无法使用人脸识别登录，确定要删除吗？',
        success: async (res) => {
          if (res.confirm) {
            this.loading = true
            try {
              const res = await faceApi.deleteFace()
              if (res.code === 0) {
                uni.showToast({ title: '已删除', icon: 'success' })
                this.hasFace = false
                this.faceInfo = null
              } else {
                throw new Error(res.message || '删除失败')
              }
            } catch (error) {
              uni.showToast({ title: error.message || '删除失败', icon: 'none' })
            } finally {
              this.loading = false
            }
          }
        }
      })
    },

    // 取消预览
    cancelPreview() {
      this.previewImage = ''
      this.tempFilePath = ''
    },

    // 选择图片封装
    chooseImage() {
      return new Promise((resolve, reject) => {
        uni.chooseImage({
          count: 1,
          sizeType: ['compressed'],
          sourceType: ['camera', 'album'],
          success: resolve,
          fail: (err) => reject(new Error(err.errMsg || 'cancel'))
        })
      })
    },

    // 格式化时间
    formatTime(timeStr) {
      if (!timeStr) return ''
      const date = new Date(timeStr)
      return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')}`
    },

    // 获取完整 URL
    getFullUrl(path) {
      if (!path) return ''
      if (path.startsWith('http')) return path
      // 直接使用后端地址，不依赖 request.getBaseUrl()
      const baseUrl = 'http://localhost:8000'
      return baseUrl + path
    }
  }
}
</script>

<style scoped>
.container {
  min-height: 100vh;
  background-color: #f5f7fa;
  padding: 30rpx;
}

.header {
  text-align: center;
  margin-bottom: 40rpx;
}

.title {
  font-size: 40rpx;
  font-weight: bold;
  color: #333;
  display: block;
}

.subtitle {
  font-size: 26rpx;
  color: #999;
  margin-top: 10rpx;
  display: block;
}

.status-card {
  background: #fff;
  border-radius: 16rpx;
  padding: 30rpx;
  display: flex;
  align-items: center;
  margin-bottom: 30rpx;
}

.status-icon {
  font-size: 60rpx;
  margin-right: 24rpx;
}

.status-info {
  flex: 1;
}

.status-title {
  font-size: 32rpx;
  font-weight: 500;
  color: #333;
  display: block;
}

.status-desc {
  font-size: 24rpx;
  color: #999;
  margin-top: 8rpx;
  display: block;
}

.face-preview {
  background: #fff;
  border-radius: 16rpx;
  padding: 30rpx;
  margin-bottom: 30rpx;
  text-align: center;
}

.face-image {
  width: 300rpx;
  height: 300rpx;
  border-radius: 16rpx;
}

.preview-tip {
  font-size: 24rpx;
  color: #007AFF;
  margin-top: 16rpx;
  display: block;
}

.action-section {
  margin-bottom: 40rpx;
}

.action-btn {
  width: 100%;
  height: 88rpx;
  border-radius: 44rpx;
  font-size: 32rpx;
  margin-bottom: 20rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.action-btn.primary {
  background: #007AFF;
  color: #fff;
}

.action-btn.confirm {
  background: #07c160;
  color: #fff;
}

.action-btn.danger {
  background: #fff;
  color: #f44336;
  border: 2rpx solid #f44336;
}

.action-btn.cancel {
  background: #fff;
  color: #666;
  border: 2rpx solid #ddd;
}

.action-btn[disabled] {
  opacity: 0.6;
}

.tips-section {
  background: #fff;
  border-radius: 16rpx;
  padding: 30rpx;
}

.tips-title {
  font-size: 28rpx;
  font-weight: 500;
  color: #333;
  margin-bottom: 20rpx;
  display: block;
}

.tips-list {
  display: flex;
  flex-direction: column;
}

.tip-item {
  font-size: 24rpx;
  color: #666;
  line-height: 40rpx;
}
</style>
