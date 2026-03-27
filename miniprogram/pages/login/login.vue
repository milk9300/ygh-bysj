<template>
  <view class="container">
    <view class="login-box">
      <!-- Logo 区域 -->
      <view class="logo-section">
        <view class="logo">📦</view>
        <text class="app-name">校园快递代取</text>
        <text class="app-desc">便捷、快速、安全</text>
      </view>

      <!-- 登录按钮 -->
      <view class="login-section">
        <button 
          class="login-btn" 
          @click="handleWechatLogin"
          :loading="loading"
          :disabled="loading"
        >
          <text v-if="!loading">微信一键登录</text>
          <text v-else>登录中...</text>
        </button>
        
        <!-- 人脸登录按钮 -->
        <button 
          class="face-login-btn" 
          @click="handleFaceLogin"
          :disabled="loading"
        >
          <text>👤 人脸识别登录</text>
        </button>
        
        <text class="login-tip">点击登录即表示同意《用户协议》和《隐私政策》</text>
      </view>

      <!-- 测试账号区域（开发模式） -->
      <view class="test-section">
        <view class="test-title">
          <text class="test-line"></text>
          <text class="test-text">测试账号（开发模式）</text>
          <text class="test-line"></text>
        </view>
        <view class="test-accounts">
          <view 
            class="test-account" 
            v-for="account in testAccounts" 
            :key="account.mock_id"
            @click="handleMockLogin(account)"
          >
            <view class="account-avatar">{{ account.role === 1 ? '🏃' : '👤' }}</view>
            <view class="account-info">
              <text class="account-name">{{ account.nickname }}</text>
              <text class="account-role">{{ account.role_display }}</text>
            </view>
          </view>
        </view>
      </view>

      <!-- 登录失败重试提示 -->
      <view v-if="loginError" class="error-section">
        <text class="error-text">{{ loginError }}</text>
        <text class="retry-text" @click="handleWechatLogin">点击重试</text>
      </view>
    </view>
  </view>
</template>

<script>
import { userApi, faceApi, request } from '@/api'

export default {
  data() {
    return {
      loading: false,
      loginError: '',
      testAccounts: [
        { mock_id: 'test_user_1', nickname: '测试用户1', role: 0, role_display: '普通用户' },
        { mock_id: 'test_user_2', nickname: '测试用户2', role: 0, role_display: '普通用户' },
        { mock_id: 'test_runner_1', nickname: '测试跑腿员1', role: 1, role_display: '跑腿员' },
        { mock_id: 'test_runner_2', nickname: '测试跑腿员2', role: 1, role_display: '跑腿员' },
      ]
    }
  },
  onLoad() {
    // 检查是否已登录
    this.checkLoginStatus()
  },
  methods: {
    // 检查登录状态
    checkLoginStatus() {
      const token = request.getToken()
      const userInfo = uni.getStorageSync('userInfo')
      
      if (token && userInfo) {
        // 已登录，检查用户信息是否完整
        if (!userInfo.phone || !userInfo.dormitory) {
          // 跳转到完善信息页面
          uni.redirectTo({
            url: '/pages/profile/info/info'
          })
        } else {
          // 跳转到首页
          uni.switchTab({
            url: '/pages/index/index'
          })
        }
      }
    },
    
    // 处理微信登录
    async handleWechatLogin() {
      if (this.loading) return
      
      this.loading = true
      this.loginError = ''
      
      try {
        // 调用微信登录获取 code
        const loginRes = await this.wxLogin()
        const code = loginRes.code
        
        if (!code) {
          throw new Error('获取登录凭证失败')
        }
        
        // 调用后端登录接口
        const res = await userApi.wechatLogin(code)
        
        // 后端返回格式: { code: 0, message: 'success', data: { token, user, ... } }
        // 检查业务状态码
        if (res.code !== 0) {
          throw new Error(res.message || '登录失败')
        }
        
        this.handleLoginSuccess(res.data)
      } catch (error) {
        console.error('登录失败:', error)
        this.loginError = error.message || '登录失败，请重试'
        uni.showToast({
          title: this.loginError,
          icon: 'none'
        })
      } finally {
        this.loading = false
      }
    },
    
    // 处理人脸登录
    async handleFaceLogin() {
      if (this.loading) return
      
      this.loginError = ''
      
      try {
        // 选择图片（拍照或从相册选择）
        const imageRes = await this.chooseImage()
        const tempFilePath = imageRes.tempFilePaths[0]
        
        this.loading = true
        
        uni.showLoading({ 
          title: '上传图片中...',
          mask: true 
        })
        
        // 上传图片（人脸登录不需要 token，使用特殊上传方式）
        const uploadRes = await this.uploadFaceImageForLogin(tempFilePath)
        const faceImagePath = uploadRes.url
        
        uni.showLoading({ 
          title: '正在识别人脸...',
          mask: true 
        })
        
        // 调用人脸登录接口（异步）
        const loginRes = await faceApi.login(faceImagePath)
        
        if (loginRes.code !== 0) {
          throw new Error(loginRes.message || '提交失败')
        }
        
        const taskId = loginRes.data.task_id
        
        // 轮询查询任务状态
        await this.pollTaskStatus(taskId)
        
      } catch (error) {
        uni.hideLoading()
        console.error('人脸登录失败:', error)
        
        // 用户取消选择图片不提示错误
        if (error.message && error.message.includes('cancel')) {
          return
        }
        
        this.loginError = error.message || '人脸登录失败，请重试'
        uni.showToast({
          title: this.loginError,
          icon: 'none',
          duration: 3000
        })
      } finally {
        this.loading = false
      }
    },
    
    // 轮询查询任务状态
    async pollTaskStatus(taskId) {
      const maxAttempts = 30  // 最多轮询 30 次
      const interval = 2000   // 每 2 秒查询一次
      let attempts = 0
      
      return new Promise((resolve, reject) => {
        const poll = async () => {
          attempts++
          
          try {
            const res = await faceApi.getLoginTaskStatus(taskId)
            
            if (res.code === 0) {
              const { status, result } = res.data
              
              if (status === 'success') {
                // 识别成功
                uni.hideLoading()
                this.handleLoginSuccess(result)
                resolve()
              } else if (status === 'failed') {
                // 识别失败
                uni.hideLoading()
                reject(new Error(res.data.error || '人脸识别失败'))
              } else if (status === 'processing' || status === 'pending') {
                // 继续轮询
                if (attempts >= maxAttempts) {
                  uni.hideLoading()
                  reject(new Error('识别超时，请重试'))
                } else {
                  // 更新提示信息
                  uni.showLoading({ 
                    title: `识别中... (${attempts}/${maxAttempts})`,
                    mask: true 
                  })
                  setTimeout(poll, interval)
                }
              }
            } else {
              // 查询失败
              if (attempts >= maxAttempts) {
                uni.hideLoading()
                reject(new Error('查询失败，请重试'))
              } else {
                setTimeout(poll, interval)
              }
            }
          } catch (error) {
            if (attempts >= maxAttempts) {
              uni.hideLoading()
              reject(error)
            } else {
              setTimeout(poll, interval)
            }
          }
        }
        
        // 开始轮询
        poll()
      })
    },
    
    // 选择图片
    chooseImage() {
      return new Promise((resolve, reject) => {
        uni.chooseImage({
          count: 1,
          // 压缩图片以加快上传和处理速度
          sizeType: ['compressed'],
          sourceType: ['camera', 'album'],
          // 限制图片质量，减少处理时间
          quality: 80,
          success: resolve,
          fail: (err) => reject(new Error(err.errMsg || 'cancel'))
        })
      })
    },
    
    // 上传人脸图片（登录时无 token，使用公开上传接口）
    uploadFaceImageForLogin(tempFilePath) {
      return new Promise((resolve, reject) => {
        uni.uploadFile({
          url: 'http://localhost:8000/api/face-auth/upload/',
          filePath: tempFilePath,
          name: 'file',
          success: (res) => {
            if (res.statusCode === 200) {
              try {
                const data = JSON.parse(res.data)
                if (data.code === 0) {
                  resolve(data.data)
                } else {
                  reject(new Error(data.message || '上传失败'))
                }
              } catch (e) {
                reject(new Error('解析响应失败'))
              }
            } else {
              reject(new Error('上传失败'))
            }
          },
          fail: (err) => reject(new Error(err.errMsg || '网络错误'))
        })
      })
    },
    
    // 处理模拟登录
    async handleMockLogin(account) {
      if (this.loading) return
      
      this.loading = true
      this.loginError = ''
      
      try {
        const res = await userApi.mockLogin(account.mock_id)
        
        if (res.code !== 0) {
          throw new Error(res.message || '登录失败')
        }
        
        this.handleLoginSuccess(res.data)
      } catch (error) {
        console.error('模拟登录失败:', error)
        this.loginError = error.message || '登录失败，请重试'
        uni.showToast({
          title: this.loginError,
          icon: 'none'
        })
      } finally {
        this.loading = false
      }
    },
    
    // 处理登录成功
    handleLoginSuccess(data) {
      const { token, user } = data || {}
      
      if (!token) {
        throw new Error('登录响应异常：未返回有效token')
      }
      
      // 保存 token
      request.setToken(token)
      
      // 保存用户信息
      if (user) {
        uni.setStorageSync('userInfo', user)
      }
      
      uni.showToast({
        title: '登录成功',
        icon: 'success'
      })
      
      // 检查用户信息是否完整
      if (user && (!user.phone || !user.dormitory)) {
        // 跳转到完善信息页面
        setTimeout(() => {
          uni.redirectTo({
            url: '/pages/profile/info/info'
          })
        }, 1500)
      } else {
        // 跳转到首页
        setTimeout(() => {
          uni.switchTab({
            url: '/pages/index/index'
          })
        }, 1500)
      }
    },
    
    // 封装微信登录为 Promise
    wxLogin() {
      return new Promise((resolve, reject) => {
        uni.login({
          provider: 'weixin',
          success: (res) => {
            resolve(res)
          },
          fail: () => {
            reject(new Error('微信登录失败，请检查网络'))
          }
        })
      })
    }
  }
}
</script>

<style scoped>
.container {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  background: linear-gradient(180deg, #f5f7fa 0%, #ffffff 100%);
  padding: 40rpx;
}

.login-box {
  width: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.logo-section {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-bottom: 60rpx;
}

.logo {
  font-size: 120rpx;
  margin-bottom: 20rpx;
}

.app-name {
  font-size: 44rpx;
  font-weight: bold;
  color: #333333;
  margin-bottom: 10rpx;
}

.app-desc {
  font-size: 28rpx;
  color: #999999;
}

.login-section {
  width: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.login-btn {
  width: 100%;
  height: 96rpx;
  background-color: #07c160;
  color: #ffffff;
  font-size: 34rpx;
  border-radius: 48rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  border: none;
}

.login-btn:active {
  background-color: #06ad56;
}

.login-btn[disabled] {
  background-color: #a0d9b8;
}

/* 人脸登录按钮 */
.face-login-btn {
  width: 100%;
  height: 96rpx;
  background-color: #ffffff;
  color: #007AFF;
  font-size: 34rpx;
  border-radius: 48rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 2rpx solid #007AFF;
  margin-top: 24rpx;
}

.face-login-btn:active {
  background-color: #f0f7ff;
}

.face-login-btn[disabled] {
  opacity: 0.6;
}

.login-tip {
  font-size: 24rpx;
  color: #999999;
  margin-top: 20rpx;
  text-align: center;
}

/* 测试账号区域 */
.test-section {
  width: 100%;
  margin-top: 60rpx;
}

.test-title {
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 30rpx;
}

.test-line {
  width: 80rpx;
  height: 1rpx;
  background-color: #e0e0e0;
}

.test-text {
  font-size: 24rpx;
  color: #999999;
  margin: 0 20rpx;
}

.test-accounts {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
}

.test-account {
  width: 48%;
  display: flex;
  align-items: center;
  background-color: #ffffff;
  border: 1rpx solid #e0e0e0;
  border-radius: 16rpx;
  padding: 24rpx;
  margin-bottom: 20rpx;
}

.test-account:active {
  background-color: #f5f5f5;
}

.account-avatar {
  font-size: 48rpx;
  margin-right: 16rpx;
}

.account-info {
  display: flex;
  flex-direction: column;
}

.account-name {
  font-size: 28rpx;
  color: #333333;
  font-weight: 500;
}

.account-role {
  font-size: 22rpx;
  color: #999999;
  margin-top: 4rpx;
}

.error-section {
  margin-top: 40rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.error-text {
  font-size: 26rpx;
  color: #f44336;
  margin-bottom: 10rpx;
}

.retry-text {
  font-size: 26rpx;
  color: #007AFF;
  text-decoration: underline;
}
</style>
