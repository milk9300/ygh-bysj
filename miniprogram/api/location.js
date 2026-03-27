/**
 * 地点模块 API
 */
import request from './request'

export default {
  /**
   * 获取快递站列表
   * @returns {Promise}
   */
  getStations() {
    return request.get('/locations/stations/', {}, { showLoading: false })
  },

  /**
   * 获取宿舍楼列表
   * @returns {Promise}
   */
  getDormitories() {
    return request.get('/locations/dormitories/', {}, { showLoading: false })
  },

  /**
   * 计算配送价格
   * @param {Object} data - 计算参数
   * @param {string} data.package_type - 包裹类型 (small/large/urgent)
   * @param {number} data.urgent_price - 紧急订单自定义价格（仅 urgent 类型需要）
   * @returns {Promise}
   */
  calculatePrice(data) {
    return request.post('/locations/calculate-price/', data, { showLoading: false })
  }
}
