/**
 * API 模块统一导出
 */
import request from './request'
import userApi from './user'
import orderApi from './order'
import walletApi from './wallet'
import locationApi from './location'
import reviewApi from './review'
import notificationApi from './notification'
import faceApi from './face'

export {
  request,
  userApi,
  orderApi,
  walletApi,
  locationApi,
  reviewApi,
  notificationApi,
  faceApi
}

export default {
  request,
  user: userApi,
  order: orderApi,
  wallet: walletApi,
  location: locationApi,
  review: reviewApi,
  notification: notificationApi,
  face: faceApi
}
