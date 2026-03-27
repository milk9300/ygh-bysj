/**
 * 订单模块 API
 */
import request from './request'

export default {
  /**
   * 创建订单
   * @param {Object} data - 订单信息
   * @param {number} data.station - 快递站ID
   * @param {number} data.dormitory - 宿舍楼ID
   * @param {string} data.pickup_code - 取件码
   * @param {string} data.receiver_name - 收件人姓名
   * @param {string} data.address_detail - 详细地址
   * @param {string} data.remark - 备注
   * @param {string} data.package_type - 包裹类型 (small/large/urgent)
   * @param {number} data.urgent_price - 紧急订单自定义价格（仅 urgent 类型需要）
   * @returns {Promise}
   */
  create(data) {
    return request.post('/orders/', data)
  },

  /**
   * 获取订单列表（我的订单）
   * @param {Object} params - 查询参数
   * @param {number} params.status - 订单状态筛选
   * @param {number} params.page - 页码
   * @param {number} params.page_size - 每页数量
   * @returns {Promise}
   */
  getList(params = {}) {
    return request.get('/orders/', params)
  },

  /**
   * 获取订单详情
   * @param {number} id - 订单ID
   * @returns {Promise}
   */
  getDetail(id) {
    return request.get(`/orders/${id}/`)
  },

  /**
   * 获取订单大厅列表（待接单订单）
   * @param {Object} params - 查询参数
   * @param {number} params.page - 页码
   * @param {number} params.page_size - 每页数量
   * @returns {Promise}
   */
  getHall(params = {}) {
    return request.get('/orders/hall/', params)
  },

  /**
   * 接单
   * @param {number} id - 订单ID
   * @returns {Promise}
   */
  accept(id) {
    return request.post(`/orders/${id}/accept/`)
  },

  /**
   * 确认取件
   * @param {number} id - 订单ID
   * @returns {Promise}
   */
  pickup(id) {
    return request.post(`/orders/${id}/pickup/`)
  },

  /**
   * 确认送达
   * @param {number} id - 订单ID
   * @returns {Promise}
   */
  deliver(id) {
    return request.post(`/orders/${id}/deliver/`)
  },

  /**
   * 确认完成
   * @param {number} id - 订单ID
   * @returns {Promise}
   */
  complete(id) {
    return request.post(`/orders/${id}/complete/`)
  },

  /**
   * 取消订单
   * @param {number} id - 订单ID
   * @returns {Promise}
   */
  cancel(id) {
    return request.post(`/orders/${id}/cancel/`)
  },

  /**
   * 处理取消申请（跑腿员）
   * @param {number} id - 订单ID
   * @param {boolean} agree - 是否同意取消
   * @returns {Promise}
   */
  handleCancelRequest(id, agree) {
    return request.post(`/orders/${id}/handle-cancel/`, { agree })
  },

  /**
   * 获取跑腿员配送订单列表
   * @param {Object} params - 查询参数
   * @returns {Promise}
   */
  getRunnerOrders(params = {}) {
    return request.get('/orders/runner/', params)
  }
}
