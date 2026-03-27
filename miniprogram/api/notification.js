/**
 * 通知模块 API
 */
import request from './request'

export default {
  /**
   * 获取通知列表
   * @param {Object} params - 查询参数
   * @param {boolean} params.is_read - 是否已读筛选
   * @param {number} params.page - 页码
   * @param {number} params.page_size - 每页数量
   * @returns {Promise}
   */
  getList(params = {}) {
    return request.get('/notifications/', params)
  },

  /**
   * 获取通知详情
   * @param {number} id - 通知ID
   * @returns {Promise}
   */
  getDetail(id) {
    return request.get(`/notifications/${id}/`)
  },

  /**
   * 标记通知为已读
   * @param {Array<number>} notificationIds - 通知ID列表（可选，不传则标记所有）
   * @returns {Promise}
   */
  markAsRead(notificationIds = null) {
    const data = notificationIds ? { notification_ids: notificationIds } : {}
    return request.post('/notifications/mark-read/', data)
  },

  /**
   * 标记所有通知为已读
   * @returns {Promise}
   */
  markAllAsRead() {
    return request.post('/notifications/mark-read/', {})
  },

  /**
   * 获取未读通知数量
   * @returns {Promise}
   */
  getUnreadCount() {
    return request.get('/notifications/unread-count/', {}, { showLoading: false })
  }
}
