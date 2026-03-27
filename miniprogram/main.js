import Vue from 'vue'
import App from './App.vue'

Vue.config.productionTip = false

// 全局配置
Vue.prototype.$config = {
  // 后端 API 基础地址（开发环境）
  baseUrl: 'http://localhost:8000/api'
}

App.mpType = 'app'

const app = new Vue({
  ...App
})
app.$mount()
