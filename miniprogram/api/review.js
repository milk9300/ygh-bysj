/**
 * 评价模块 API
 */
import request from './request'

export default {
  /**
   * 提交评价
   * @param {Object} data - 评价信息
   * @param {number} data.order - 订单ID
   * @param {number} data.rating - 评分 (1-5)
   * @param {string} data.content - 评价内容
   * @returns {Promise}
   */
  create(data) {
    return request.post('/reviews/', data)
  },

  /**
   * 获取跑腿员评价列表
   * @param {number} runnerId - 跑腿员ID
   * @param {Object} params - 查询参数
   * @returns {Promise}
   */
  getRunnerReviews(runnerId, params = {}) {
    return request.get(`/reviews/runner/${runnerId}/`, params)
  }
}
