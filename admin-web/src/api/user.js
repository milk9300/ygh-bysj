import request from './request'

/**
 * 管理员登录
 * @param {Object} data - { username, password }
 */
export function login(data) {
  return request({
    url: '/users/admin-login/',
    method: 'post',
    data
  })
}

/**
 * 获取管理员信息
 */
export function getAdminInfo() {
  return request({
    url: '/users/profile/',
    method: 'get'
  })
}

/**
 * 获取用户列表（管理员）
 * @param {Object} params - 查询参数
 */
export function getUserList(params) {
  return request({
    url: '/users/admin/users/',
    method: 'get',
    params
  })
}

/**
 * 获取用户详情（管理员）
 * @param {number} id - 用户ID
 */
export function getUserDetail(id) {
  return request({
    url: `/users/admin/users/${id}/`,
    method: 'get'
  })
}

/**
 * 获取跑腿员申请列表（管理员）
 * @param {Object} params - 查询参数
 */
export function getRunnerApplications(params) {
  return request({
    url: '/users/admin/runner-applications/',
    method: 'get',
    params
  })
}

/**
 * 审核跑腿员申请（管理员）
 * @param {number} id - 申请ID
 * @param {Object} data - { action, reject_reason }
 */
export function auditRunnerApplication(id, data) {
  return request({
    url: `/users/admin/runner-applications/${id}/review/`,
    method: 'post',
    data
  })
}
