/**
 * 用户模块 API
 */
import request from './request'

// 后端 API 基础地址
const BASE_URL = 'http://localhost:8000/api'

export default {
  /**
   * 微信登录
   * @param {string} code - 微信登录凭证
   * @returns {Promise}
   */
  wechatLogin(code) {
    return request.post('/users/wechat-login/', { code })
  },

  /**
   * 模拟登录（开发测试用）
   * @param {string} mockId - 模拟用户标识
   * @returns {Promise}
   */
  mockLogin(mockId) {
    return request.post('/users/mock-login/', { mock_id: mockId })
  },

  /**
   * 获取当前用户信息
   * @returns {Promise}
   */
  getProfile() {
    return request.get('/users/profile/')
  },

  /**
   * 更新用户信息
   * @param {Object} data - 用户信息
   * @param {string} data.phone - 手机号
   * @param {number} data.dormitory - 宿舍楼ID
   * @param {string} data.room_number - 房间号
   * @returns {Promise}
   */
  updateProfile(data) {
    return request.put('/users/profile/', data)
  },

  /**
   * 上传图片
   * @param {string} filePath - 本地文件路径
   * @returns {Promise} 返回包含 url 的对象
   */
  uploadImage(filePath) {
    return new Promise((resolve, reject) => {
      const token = uni.getStorageSync('token')
      
      uni.uploadFile({
        url: BASE_URL + '/users/upload-image/',
        filePath: filePath,
        name: 'file',
        header: {
          'Authorization': `Bearer ${token}`
        },
        success: (res) => {
          if (res.statusCode === 200) {
            const data = JSON.parse(res.data)
            resolve(data)
          } else if (res.statusCode === 401) {
            uni.showToast({ title: '登录已过期', icon: 'none' })
            reject(new Error('未授权'))
          } else {
            const data = JSON.parse(res.data)
            reject(new Error(data.message || '上传失败'))
          }
        },
        fail: (err) => {
          reject(new Error('网络错误，上传失败'))
        }
      })
    })
  },

  /**
   * 提交跑腿员申请
   * @param {Object} data - 申请信息
   * @param {string} data.real_name - 真实姓名
   * @param {string} data.student_id - 学号
   * @param {string} data.phone - 联系电话
   * @param {string} data.id_card_image - 学生证照片URL
   * @returns {Promise}
   */
  applyRunner(data) {
    return request.post('/users/runner-apply/', data)
  },

  /**
   * 获取跑腿员申请状态
   * @returns {Promise}
   */
  getRunnerApplicationStatus() {
    return request.get('/users/runner-apply/')
  }
}
