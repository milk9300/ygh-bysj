import request from './request'

/**
 * 获取订单列表（管理员）
 * @param {Object} params - 查询参数
 * @param {string} params.search - 搜索关键词（订单ID、取件码、收件人）
 * @param {number} params.status - 状态筛选（0-6）
 * @param {string} params.start_date - 开始日期（YYYY-MM-DD）
 * @param {string} params.end_date - 结束日期（YYYY-MM-DD）
 * @param {number} params.page - 页码
 * @param {number} params.page_size - 每页数量
 */
export function getOrderList(params) {
  return request({
    url: '/orders/admin/orders/',
    method: 'get',
    params
  })
}

/**
 * 获取订单详情（管理员）
 * @param {number} id - 订单ID
 */
export function getOrderDetail(id) {
  return request({
    url: `/orders/admin/orders/${id}/`,
    method: 'get'
  })
}

/**
 * 获取订单统计数据
 */
export function getOrderStats() {
  return request({
    url: '/orders/stats/',
    method: 'get'
  })
}

/**
 * 获取订单趋势数据（管理员）
 * @param {Object} params - 查询参数
 * @param {number} params.days - 统计天数（默认7天）
 */
export function getOrderTrend(params) {
  return request({
    url: '/orders/admin/trend/',
    method: 'get',
    params
  })
}
