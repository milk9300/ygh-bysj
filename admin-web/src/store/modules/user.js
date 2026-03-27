import { login, getAdminInfo } from '@/api/user'

const state = {
  token: localStorage.getItem('admin_token') || '',
  userInfo: null
}

const mutations = {
  SET_TOKEN(state, token) {
    state.token = token
    if (token) {
      localStorage.setItem('admin_token', token)
    } else {
      localStorage.removeItem('admin_token')
    }
  },
  SET_USER_INFO(state, userInfo) {
    state.userInfo = userInfo
  }
}

const actions = {
  // 管理员登录
  async login({ commit }, loginForm) {
    const res = await login(loginForm)
    if (res.code === 0) {
      commit('SET_TOKEN', res.data.token)
      return res
    }
    throw new Error(res.message || '登录失败')
  },

  // 获取管理员信息
  async getInfo({ commit }) {
    const res = await getAdminInfo()
    if (res.code === 0) {
      commit('SET_USER_INFO', res.data)
      return res
    }
    throw new Error(res.message || '获取用户信息失败')
  },

  // 退出登录
  logout({ commit }) {
    commit('SET_TOKEN', '')
    commit('SET_USER_INFO', null)
  }
}

export default {
  namespaced: true,
  state,
  mutations,
  actions
}
