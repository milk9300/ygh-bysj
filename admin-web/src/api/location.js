import request from './request'

/**
 * 获取快递站列表
 * @param {Object} params - 查询参数
 */
export function getStationList(params) {
  return request({
    url: '/locations/stations/',
    method: 'get',
    params
  })
}

/**
 * 创建快递站
 * @param {Object} data - 快递站数据
 */
export function createStation(data) {
  return request({
    url: '/locations/stations/',
    method: 'post',
    data
  })
}

/**
 * 更新快递站
 * @param {number} id - 快递站ID
 * @param {Object} data - 快递站数据
 */
export function updateStation(id, data) {
  return request({
    url: `/locations/stations/${id}/`,
    method: 'put',
    data
  })
}

/**
 * 删除快递站
 * @param {number} id - 快递站ID
 */
export function deleteStation(id) {
  return request({
    url: `/locations/stations/${id}/`,
    method: 'delete'
  })
}

/**
 * 获取宿舍楼列表
 * @param {Object} params - 查询参数
 */
export function getDormitoryList(params) {
  return request({
    url: '/locations/dormitories/',
    method: 'get',
    params
  })
}

/**
 * 创建宿舍楼
 * @param {Object} data - 宿舍楼数据
 */
export function createDormitory(data) {
  return request({
    url: '/locations/dormitories/',
    method: 'post',
    data
  })
}

/**
 * 更新宿舍楼
 * @param {number} id - 宿舍楼ID
 * @param {Object} data - 宿舍楼数据
 */
export function updateDormitory(id, data) {
  return request({
    url: `/locations/dormitories/${id}/`,
    method: 'put',
    data
  })
}

/**
 * 删除宿舍楼
 * @param {number} id - 宿舍楼ID
 */
export function deleteDormitory(id) {
  return request({
    url: `/locations/dormitories/${id}/`,
    method: 'delete'
  })
}

/**
 * 获取价格规则
 */
export function getPriceRules() {
  return request({
    url: '/locations/price-rules/',
    method: 'get'
  })
}

/**
 * 创建价格规则
 * @param {Object} data - 规则数据
 */
export function createPriceRule(data) {
  return request({
    url: '/locations/price-rules/',
    method: 'post',
    data
  })
}

/**
 * 更新价格规则
 * @param {number} id - 规则ID
 * @param {Object} data - 规则数据
 */
export function updatePriceRule(id, data) {
  return request({
    url: `/locations/price-rules/${id}/`,
    method: 'put',
    data
  })
}
