/**
 * 人脸认证 API
 * 校园快递代取平台 - 人脸识别登录模块
 */
import request from './request'

// 后端 API 基础地址
const BASE_URL = 'http://localhost:8000/api'

const faceApi = {
  /**
   * 人脸注册（绑定人脸到当前用户）
   * 需要先登录后才能调用
   * @param {string} faceImage - 人脸照片路径（通过上传接口获取）
   */
  register(faceImage) {
    return request.post('/face-auth/register/', {
      face_image: faceImage
    })
  },

  /**
   * 人脸登录（异步）
   * 无需登录即可调用，通过人脸识别匹配用户
   * 返回任务 ID，需要轮询查询结果
   * @param {string} faceImage - 人脸照片路径（通过上传接口获取）
   */
  login(faceImage) {
    return request.post('/face-auth/login/', {
      face_image: faceImage
    })
  },

  /**
   * 查询人脸登录任务状态
   * @param {string} taskId - 任务 ID
   */
  getLoginTaskStatus(taskId) {
    return request.get(`/face-auth/login/status/${taskId}/`)
  },

  /**
   * 查询人脸绑定状态
   * 需要登录
   */
  getStatus() {
    return request.get('/face-auth/status/')
  },

  /**
   * 删除人脸绑定
   * 需要登录
   */
  deleteFace() {
    return request.delete('/face-auth/delete/')
  },

  /**
   * 上传人脸照片
   * 封装图片上传逻辑，返回可用于人脸识别的图片路径
   * @param {string} tempFilePath - 小程序临时文件路径
   */
  uploadFaceImage(tempFilePath) {
    return new Promise((resolve, reject) => {
      const token = request.getToken()
      
      uni.uploadFile({
        url: BASE_URL + '/users/upload-image/',
        filePath: tempFilePath,
        name: 'file',
        header: {
          'Authorization': token ? `Bearer ${token}` : ''
        },
        success: (res) => {
          if (res.statusCode === 200) {
            try {
              const data = JSON.parse(res.data)
              if (data.code === 0) {
                resolve(data.data)
              } else {
                reject(new Error(data.message || '上传失败'))
              }
            } catch (e) {
              reject(new Error('解析响应失败'))
            }
          } else {
            reject(new Error('上传失败'))
          }
        },
        fail: (err) => {
          reject(new Error(err.errMsg || '网络错误'))
        }
      })
    })
  }
}

export default faceApi
