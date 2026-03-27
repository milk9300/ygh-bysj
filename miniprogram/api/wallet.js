/**
 * 钱包模块 API
 */
import request from './request'

export default {
  /**
   * 获取钱包余额
   * @returns {Promise}
   */
  getBalance() {
    return request.get('/wallet/balance/')
  },

  /**
   * 充值（模拟）
   * @param {Object} data - 充值信息
   * @param {number} data.amount - 充值金额
   * @returns {Promise}
   */
  recharge(data) {
    return request.post('/wallet/recharge/', data)
  },

  /**
   * 申请提现（模拟）
   * @param {Object} data - 提现信息
   * @param {number} data.amount - 提现金额
   * @returns {Promise}
   */
  withdraw(data) {
    return request.post('/wallet/withdraw/', data)
  },

  /**
   * 获取交易记录
   * @param {Object} params - 查询参数
   * @param {string} params.type - 交易类型筛选
   * @param {number} params.page - 页码
   * @param {number} params.page_size - 每页数量
   * @returns {Promise}
   */
  getTransactions(params = {}) {
    return request.get('/wallet/transactions/', params)
  },

  /**
   * 获取收入统计（跑腿员专用）
   * @returns {Promise}
   */
  getIncomeStats() {
    return request.get('/wallet/income-stats/')
  }
}
