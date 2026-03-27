import request from './request'

/**
 * 获取仪表盘统计数据
 */
export function getDashboardStats() {
  return request({
    url: '/users/admin/dashboard/',
    method: 'get'
  })
}

/**
 * 获取最近订单
 * @param {number} limit - 数量限制
 */
export function getRecentOrders(limit = 10) {
  return request({
    url: '/orders/admin/orders/',
    method: 'get',
    params: { page_size: limit }
  })
}

/**
 * 获取订单趋势数据
 * @param {number} days - 天数
 */
export function getOrderTrend(days = 7) {
  return request({
    url: '/orders/admin/trend/',
    method: 'get',
    params: { days }
  })
}
