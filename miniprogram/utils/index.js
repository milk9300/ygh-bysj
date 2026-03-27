/**
 * 工具函数模块
 */

/**
 * 订单状态映射
 */
export const ORDER_STATUS = {
  0: { text: '待接单', color: '#ff9800' },
  1: { text: '已接单', color: '#2196f3' },
  2: { text: '已取件', color: '#9c27b0' },
  3: { text: '已送达', color: '#4caf50' },
  4: { text: '已完成', color: '#607d8b' },
  5: { text: '已取消', color: '#f44336' },
  6: { text: '申请取消中', color: '#ff5722' }
}

/**
 * 包裹类型映射
 */
export const PACKAGE_TYPE = {
  small: { text: '小件', price: 1 },
  large: { text: '大件', price: 2 },
  urgent: { text: '紧急', price: null }
}

/**
 * 交易类型映射
 */
export const TRANSACTION_TYPE = {
  recharge: { text: '充值', color: '#4caf50' },
  payment: { text: '支付', color: '#f44336' },
  income: { text: '收入', color: '#4caf50' },
  refund: { text: '退款', color: '#2196f3' },
  withdraw: { text: '提现', color: '#ff9800' }
}

/**
 * 用户角色映射
 */
export const USER_ROLE = {
  0: '普通用户',
  1: '跑腿员',
  2: '管理员'
}

/**
 * 格式化日期时间
 * @param {string|Date} date - 日期
 * @param {string} format - 格式
 * @returns {string}
 */
export function formatDateTime(date, format = 'YYYY-MM-DD HH:mm') {
  if (!date) return ''
  
  const d = new Date(date)
  if (isNaN(d.getTime())) return ''
  
  const year = d.getFullYear()
  const month = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  const hours = String(d.getHours()).padStart(2, '0')
  const minutes = String(d.getMinutes()).padStart(2, '0')
  const seconds = String(d.getSeconds()).padStart(2, '0')
  
  return format
    .replace('YYYY', year)
    .replace('MM', month)
    .replace('DD', day)
    .replace('HH', hours)
    .replace('mm', minutes)
    .replace('ss', seconds)
}

/**
 * 格式化金额
 * @param {number} amount - 金额
 * @param {number} decimals - 小数位数
 * @returns {string}
 */
export function formatMoney(amount, decimals = 2) {
  if (amount === null || amount === undefined) return '0.00'
  return Number(amount).toFixed(decimals)
}

/**
 * 格式化手机号（隐藏中间4位）
 * @param {string} phone - 手机号
 * @returns {string}
 */
export function formatPhone(phone) {
  if (!phone || phone.length !== 11) return phone
  return phone.replace(/(\d{3})\d{4}(\d{4})/, '$1****$2')
}

/**
 * 检查用户信息是否完整
 * @param {Object} user - 用户信息
 * @returns {boolean}
 */
export function isUserInfoComplete(user) {
  if (!user) return false
  return !!(user.phone && user.dormitory && user.room_number)
}

/**
 * 获取订单状态信息
 * @param {number} status - 状态码
 * @returns {Object}
 */
export function getOrderStatus(status) {
  return ORDER_STATUS[status] || { text: '未知', color: '#999999' }
}

/**
 * 获取包裹类型信息
 * @param {string} type - 类型
 * @returns {Object}
 */
export function getPackageType(type) {
  return PACKAGE_TYPE[type] || { text: '未知', price: null }
}

/**
 * 获取交易类型信息
 * @param {string} type - 类型
 * @returns {Object}
 */
export function getTransactionType(type) {
  return TRANSACTION_TYPE[type] || { text: '未知', color: '#999999' }
}

/**
 * 防抖函数
 * @param {Function} fn - 要执行的函数
 * @param {number} delay - 延迟时间（毫秒）
 * @returns {Function}
 */
export function debounce(fn, delay = 300) {
  let timer = null
  return function(...args) {
    if (timer) clearTimeout(timer)
    timer = setTimeout(() => {
      fn.apply(this, args)
    }, delay)
  }
}

/**
 * 节流函数
 * @param {Function} fn - 要执行的函数
 * @param {number} interval - 间隔时间（毫秒）
 * @returns {Function}
 */
export function throttle(fn, interval = 300) {
  let lastTime = 0
  return function(...args) {
    const now = Date.now()
    if (now - lastTime >= interval) {
      lastTime = now
      fn.apply(this, args)
    }
  }
}

/**
 * 检查用户是否已绑定人脸
 * 未绑定时显示模态框提示，点击确认跳转到绑定页面
 * @param {Object} options - 配置选项
 * @param {string} options.title - 模态框标题
 * @param {string} options.content - 模态框内容
 * @returns {Promise<{hasFace: boolean, navigated: boolean}>} - 返回是否已绑定人脸及是否跳转
 */
export async function checkFaceBindingRequired(options = {}) {
  const {
    title = '需要绑定人脸',
    content = '该功能需要先绑定人脸才能使用，是否前往绑定？'
  } = options

  try {
    // 动态导入 faceApi，避免循环依赖
    const { faceApi } = await import('@/api')
    const res = await faceApi.getStatus()
    
    if (res.code === 0 && res.data.has_face) {
      // 已绑定人脸
      return { hasFace: true, navigated: false }
    }
    
    // 未绑定人脸，显示提示
    return new Promise((resolve) => {
      uni.showModal({
        title,
        content,
        confirmText: '去绑定',
        cancelText: '取消',
        success: (result) => {
          if (result.confirm) {
            // 跳转到人脸绑定页面
            uni.navigateTo({
              url: '/pages/profile/face/face'
            })
            // 标记已跳转，不要返回上一页
            resolve({ hasFace: false, navigated: true })
          } else {
            // 用户取消，需要返回上一页
            resolve({ hasFace: false, navigated: false })
          }
        },
        fail: () => {
          resolve({ hasFace: false, navigated: false })
        }
      })
    })
  } catch (error) {
    console.error('检查人脸绑定状态失败:', error)
    // 请求失败时也提示绑定
    return new Promise((resolve) => {
      uni.showModal({
        title,
        content,
        confirmText: '去绑定',
        cancelText: '取消',
        success: (result) => {
          if (result.confirm) {
            uni.navigateTo({
              url: '/pages/profile/face/face'
            })
            resolve({ hasFace: false, navigated: true })
          } else {
            resolve({ hasFace: false, navigated: false })
          }
        },
        fail: () => {
          resolve({ hasFace: false, navigated: false })
        }
      })
    })
  }
}

export default {
  ORDER_STATUS,
  PACKAGE_TYPE,
  TRANSACTION_TYPE,
  USER_ROLE,
  formatDateTime,
  formatMoney,
  formatPhone,
  isUserInfoComplete,
  getOrderStatus,
  getPackageType,
  getTransactionType,
  debounce,
  throttle,
  checkFaceBindingRequired
}
