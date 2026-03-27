/**
 * API 请求封装模块
 * 统一处理请求、响应、错误和认证
 */

// 后端 API 基础地址
const BASE_URL = 'http://localhost:8000/api'

// 请求超时时间（毫秒）
// 人脸识别需要较长处理时间，设置为 60 秒
const TIMEOUT = 60000

// 不需要 token 的接口白名单
const WHITE_LIST = [
  '/users/wechat-login/',
  '/users/mock-login/',
  '/locations/stations/',
  '/locations/dormitories/'
]

/**
 * 检查接口是否在白名单中
 * @param {string} url - 请求路径
 * @returns {boolean}
 */
function isWhiteList(url) {
  return WHITE_LIST.some(item => url.includes(item))
}

/**
 * 获取存储的 token
 * @returns {string|null}
 */
function getToken() {
  return uni.getStorageSync('token') || null
}

/**
 * 设置 token
 * @param {string} token
 */
function setToken(token) {
  uni.setStorageSync('token', token)
}

/**
 * 清除 token
 */
function clearToken() {
  uni.removeStorageSync('token')
}

/**
 * 跳转到登录页
 */
function redirectToLogin() {
  clearToken()
  uni.reLaunch({
    url: '/pages/login/login'
  })
}

/**
 * 显示错误提示
 * @param {string} message - 错误信息
 */
function showError(message) {
  uni.showToast({
    title: message || '请求失败',
    icon: 'none',
    duration: 2000
  })
}

/**
 * 核心请求方法
 * @param {Object} options - 请求配置
 * @param {string} options.url - 请求路径（不含基础地址）
 * @param {string} options.method - 请求方法
 * @param {Object} options.data - 请求数据
 * @param {Object} options.header - 自定义请求头
 * @param {boolean} options.showLoading - 是否显示加载提示
 * @param {boolean} options.showError - 是否显示错误提示
 * @returns {Promise}
 */
function request(options) {
  const {
    url,
    method = 'GET',
    data = {},
    header = {},
    showLoading = true,
    showError: shouldShowError = true
  } = options

  return new Promise((resolve, reject) => {
    // 显示加载提示
    if (showLoading) {
      uni.showLoading({
        title: '加载中...',
        mask: true
      })
    }

    // 构建请求头
    const requestHeader = {
      'Content-Type': 'application/json',
      ...header
    }

    // 添加认证 token（白名单接口除外）
    const token = getToken()
    if (token && !isWhiteList(url)) {
      requestHeader['Authorization'] = `Bearer ${token}`
    }

    // 发起请求
    uni.request({
      url: BASE_URL + url,
      method: method.toUpperCase(),
      data,
      header: requestHeader,
      timeout: TIMEOUT,
      success: (res) => {
        // 隐藏加载提示
        if (showLoading) {
          uni.hideLoading()
        }

        const { statusCode, data: responseData } = res

        // HTTP 状态码处理
        if (statusCode >= 200 && statusCode < 300) {
          // 请求成功
          resolve(responseData)
        } else if (statusCode === 401) {
          // 未授权，跳转登录
          if (shouldShowError) {
            showError('登录已过期，请重新登录')
          }
          redirectToLogin()
          reject(new Error('未授权'))
        } else if (statusCode === 403) {
          // 权限不足
          if (shouldShowError) {
            showError('权限不足')
          }
          reject(new Error('权限不足'))
        } else if (statusCode === 404) {
          // 资源不存在
          if (shouldShowError) {
            showError('请求的资源不存在')
          }
          reject(new Error('资源不存在'))
        } else {
          // 其他错误
          const errorMsg = responseData?.message || responseData?.detail || '请求失败'
          if (shouldShowError) {
            showError(errorMsg)
          }
          reject(new Error(errorMsg))
        }
      },
      fail: (err) => {
        // 隐藏加载提示
        if (showLoading) {
          uni.hideLoading()
        }

        // 网络错误处理
        let errorMsg = '网络请求失败'
        if (err.errMsg) {
          if (err.errMsg.includes('timeout')) {
            errorMsg = '请求超时，请稍后重试'
          } else if (err.errMsg.includes('fail')) {
            errorMsg = '网络连接失败，请检查网络'
          }
        }

        if (shouldShowError) {
          showError(errorMsg)
        }
        reject(new Error(errorMsg))
      }
    })
  })
}

// 导出便捷方法
export default {
  request,
  getToken,
  setToken,
  clearToken,
  
  // 获取基础 URL
  getBaseUrl() {
    return BASE_URL
  },

  // GET 请求
  get(url, data = {}, options = {}) {
    return request({ url, method: 'GET', data, ...options })
  },

  // POST 请求
  post(url, data = {}, options = {}) {
    return request({ url, method: 'POST', data, ...options })
  },

  // PUT 请求
  put(url, data = {}, options = {}) {
    return request({ url, method: 'PUT', data, ...options })
  },

  // PATCH 请求
  patch(url, data = {}, options = {}) {
    return request({ url, method: 'PATCH', data, ...options })
  },

  // DELETE 请求
  delete(url, data = {}, options = {}) {
    return request({ url, method: 'DELETE', data, ...options })
  }
}
