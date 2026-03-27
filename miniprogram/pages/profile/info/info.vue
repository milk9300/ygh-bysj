<template>
  <view class="container">
    <!-- 页面标题 -->
    <view class="header">
      <text class="title">完善个人信息</text>
      <text class="subtitle">请填写以下信息以便使用快递代取服务</text>
    </view>

    <!-- 头像和昵称区域 -->
    <view class="form-section avatar-section">
      <!-- 头像 -->
      <view class="form-item avatar-item">
        <view class="form-label">
          <text class="label-text">头像</text>
        </view>
        <button class="avatar-btn" open-type="chooseAvatar" @chooseavatar="onChooseAvatar">
          <image 
            v-if="formData.avatar" 
            :src="formData.avatar" 
            mode="aspectFill"
            class="avatar-image"
          />
          <view v-else class="avatar-placeholder">
            <text class="avatar-icon">📷</text>
          </view>
          <text class="avatar-tip">点击获取微信头像</text>
        </button>
      </view>

      <!-- 昵称 -->
      <view class="form-item">
        <view class="form-label">
          <text class="label-text">昵称</text>
        </view>
        <input 
          v-model="formData.nickname"
          type="nickname"
          maxlength="20"
          placeholder="点击获取微信昵称"
          class="form-input"
          @blur="onNicknameBlur"
        />
      </view>
    </view>

    <!-- 表单区域 -->
    <view class="form-section">
      <!-- 手机号 -->
      <view class="form-item">
        <view class="form-label">
          <text class="label-text">手机号</text>
          <text class="required">*</text>
        </view>
        <view class="form-input-wrapper">
          <input 
            v-model="formData.phone"
            type="number"
            maxlength="11"
            placeholder="请输入手机号"
            class="form-input"
          />
        </view>
      </view>

      <!-- 宿舍楼选择 -->
      <view class="form-item">
        <view class="form-label">
          <text class="label-text">宿舍楼</text>
          <text class="required">*</text>
        </view>
        <picker 
          mode="selector" 
          :range="dormitoryList" 
          range-key="name"
          @change="handleDormitoryChange"
        >
          <view class="picker-wrapper">
            <text :class="['picker-text', !selectedDormitory ? 'placeholder' : '']">
              {{ selectedDormitory ? selectedDormitory.name : '请选择宿舍楼' }}
            </text>
            <text class="picker-arrow">▼</text>
          </view>
        </picker>
      </view>

      <!-- 房间号 -->
      <view class="form-item">
        <view class="form-label">
          <text class="label-text">房间号</text>
          <text class="required">*</text>
        </view>
        <input 
          v-model="formData.room_number"
          type="text"
          maxlength="10"
          placeholder="请输入房间号，如 301"
          class="form-input"
        />
      </view>
    </view>

    <!-- 提交按钮 -->
    <view class="submit-section">
      <button 
        class="submit-btn"
        :loading="submitting"
        :disabled="submitting || !isFormValid"
        @click="handleSubmit"
      >
        {{ submitting ? '提交中...' : '保存信息' }}
      </button>
      <text class="skip-text" @click="handleSkip">稍后完善</text>
    </view>
  </view>
</template>

<script>
import { userApi, locationApi } from '@/api'

export default {
  data() {
    return {
      formData: {
        avatar: '',
        nickname: '',
        phone: '',
        dormitory: null,
        room_number: ''
      },
      dormitoryList: [],
      selectedDormitory: null,
      submitting: false,
      isFromLogin: false
    }
  },
  computed: {
    isFormValid() {
      return (
        this.formData.phone &&
        this.formData.phone.length === 11 &&
        this.formData.dormitory &&
        this.formData.room_number
      )
    }
  },
  onLoad(options) {
    // 检查是否从登录页跳转
    this.isFromLogin = options.from === 'login'
    
    // 加载宿舍楼列表
    this.loadDormitories()
    
    // 加载当前用户信息
    this.loadUserInfo()
  },
  methods: {
    // 加载宿舍楼列表
    async loadDormitories() {
      try {
        const res = await locationApi.getDormitories()
        // 后端返回格式: { code: 0, data: [...] }
        if (res.code === 0) {
          this.dormitoryList = res.data || []
        } else {
          this.dormitoryList = []
        }
      } catch (error) {
        console.error('加载宿舍楼列表失败:', error)
        uni.showToast({
          title: '加载宿舍楼失败',
          icon: 'none'
        })
      }
    },
    
    // 加载当前用户信息
    async loadUserInfo() {
      try {
        const userInfo = uni.getStorageSync('userInfo')
        if (userInfo) {
          this.formData.avatar = userInfo.avatar || ''
          this.formData.nickname = userInfo.nickname || ''
          this.formData.phone = userInfo.phone || ''
          this.formData.room_number = userInfo.room_number || ''
          
          // 如果有宿舍信息，设置选中状态
          if (userInfo.dormitory) {
            this.formData.dormitory = userInfo.dormitory
            // 等待宿舍列表加载完成后设置选中项
            this.$nextTick(() => {
              this.selectedDormitory = this.dormitoryList.find(
                d => d.id === userInfo.dormitory
              )
            })
          }
        }
      } catch (error) {
        console.error('加载用户信息失败:', error)
      }
    },
    
    // 选择微信头像
    onChooseAvatar(e) {
      const { avatarUrl } = e.detail
      if (avatarUrl) {
        this.formData.avatar = avatarUrl
      }
    },
    
    // 昵称输入完成
    onNicknameBlur(e) {
      const nickname = e.detail.value.trim()
      this.formData.nickname = nickname
    },
    
    // 处理宿舍楼选择
    handleDormitoryChange(e) {
      const index = e.detail.value
      this.selectedDormitory = this.dormitoryList[index]
      this.formData.dormitory = this.selectedDormitory.id
    },
    
    // 验证手机号格式
    validatePhone(phone) {
      const phoneReg = /^1[3-9]\d{9}$/
      return phoneReg.test(phone)
    },
    
    // 提交表单
    async handleSubmit() {
      // 表单验证
      if (!this.formData.phone) {
        uni.showToast({ title: '请输入手机号', icon: 'none' })
        return
      }
      
      if (!this.validatePhone(this.formData.phone)) {
        uni.showToast({ title: '请输入正确的手机号', icon: 'none' })
        return
      }
      
      if (!this.formData.dormitory) {
        uni.showToast({ title: '请选择宿舍楼', icon: 'none' })
        return
      }
      
      if (!this.formData.room_number) {
        uni.showToast({ title: '请输入房间号', icon: 'none' })
        return
      }
      
      this.submitting = true
      
      try {
        // 构建提交数据
        const submitData = {
          nickname: this.formData.nickname,
          phone: this.formData.phone,
          dormitory: this.formData.dormitory,
          room_number: this.formData.room_number
        }
        
        // 如果头像是本地路径（新选择的），需要先上传
        if (this.formData.avatar && this.formData.avatar.startsWith('blob:')) {
          // 本地开发环境，暂时跳过上传
          submitData.avatar = this.formData.avatar
        } else if (this.formData.avatar) {
          submitData.avatar = this.formData.avatar
        }
        
        const res = await userApi.updateProfile(submitData)
        
        // 后端返回格式: { code: 0, data: {...} }
        if (res.code === 0 && res.data) {
          // 更新本地存储的用户信息
          uni.setStorageSync('userInfo', res.data)
          
          uni.showToast({
            title: '保存成功',
            icon: 'success'
          })
          
          // 跳转到首页
          setTimeout(() => {
            uni.switchTab({
              url: '/pages/index/index'
            })
          }, 1500)
        } else {
          uni.showToast({
            title: res.message || '保存失败',
            icon: 'none'
          })
        }
      } catch (error) {
        console.error('保存失败:', error)
        uni.showToast({
          title: error.message || '保存失败',
          icon: 'none'
        })
      } finally {
        this.submitting = false
      }
    },
    
    // 跳过完善信息
    handleSkip() {
      uni.showModal({
        title: '提示',
        content: '未完善信息将无法发布订单，确定跳过吗？',
        success: (res) => {
          if (res.confirm) {
            uni.switchTab({
              url: '/pages/index/index'
            })
          }
        }
      })
    }
  }
}
</script>

<style scoped>
.container {
  min-height: 100vh;
  background-color: #f5f5f5;
  padding: 30rpx;
}

.header {
  text-align: center;
  padding: 40rpx 0 40rpx;
}

.title {
  display: block;
  font-size: 44rpx;
  font-weight: bold;
  color: #333333;
  margin-bottom: 16rpx;
}

.subtitle {
  display: block;
  font-size: 28rpx;
  color: #999999;
}

.form-section {
  background-color: #ffffff;
  border-radius: 16rpx;
  padding: 20rpx 30rpx;
  margin-bottom: 20rpx;
}

.avatar-section {
  padding: 30rpx;
}

.form-item {
  padding: 24rpx 0;
  border-bottom: 1rpx solid #f0f0f0;
}

.form-item:last-child {
  border-bottom: none;
}

.avatar-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.avatar-btn {
  display: flex;
  align-items: center;
  background: transparent;
  border: none;
  padding: 0;
  margin: 0;
  line-height: normal;
}

.avatar-btn::after {
  border: none;
}

.avatar-image {
  width: 120rpx;
  height: 120rpx;
  border-radius: 60rpx;
}

.avatar-placeholder {
  width: 120rpx;
  height: 120rpx;
  border-radius: 60rpx;
  background-color: #f0f0f0;
  display: flex;
  align-items: center;
  justify-content: center;
}

.avatar-icon {
  font-size: 48rpx;
}

.avatar-tip {
  font-size: 24rpx;
  color: #999999;
  margin-left: 16rpx;
}

.form-label {
  display: flex;
  align-items: center;
  margin-bottom: 20rpx;
}

.avatar-item .form-label {
  margin-bottom: 0;
}

.label-text {
  font-size: 30rpx;
  color: #333333;
  font-weight: 500;
}

.required {
  color: #f44336;
  margin-left: 8rpx;
}

.form-input-wrapper {
  display: flex;
  align-items: center;
}

.form-input {
  flex: 1;
  height: 80rpx;
  background-color: #f8f8f8;
  border-radius: 8rpx;
  padding: 0 20rpx;
  font-size: 28rpx;
  color: #333333;
}

.picker-wrapper {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 80rpx;
  background-color: #f8f8f8;
  border-radius: 8rpx;
  padding: 0 20rpx;
}

.picker-text {
  font-size: 28rpx;
  color: #333333;
}

.picker-text.placeholder {
  color: #999999;
}

.picker-arrow {
  font-size: 24rpx;
  color: #999999;
}

.submit-section {
  margin-top: 40rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.submit-btn {
  width: 100%;
  height: 96rpx;
  background-color: #007AFF;
  color: #ffffff;
  font-size: 34rpx;
  border-radius: 48rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  border: none;
}

.submit-btn:active {
  background-color: #0062cc;
}

.submit-btn[disabled] {
  background-color: #b3d4fc;
}

.skip-text {
  margin-top: 30rpx;
  font-size: 28rpx;
  color: #999999;
}
</style>
