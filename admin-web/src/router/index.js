import Vue from 'vue'
import VueRouter from 'vue-router'
import Layout from '@/layout/index.vue'

Vue.use(VueRouter)

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/login/index.vue'),
    meta: { title: '登录' }
  },
  {
    path: '/',
    component: Layout,
    redirect: '/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/dashboard/index.vue'),
        meta: { title: '数据仪表盘', icon: 'el-icon-s-data' }
      }
    ]
  },
  {
    path: '/users',
    component: Layout,
    redirect: '/users/list',
    meta: { title: '用户管理', icon: 'el-icon-user' },
    children: [
      {
        path: 'list',
        name: 'UserList',
        component: () => import('@/views/users/list.vue'),
        meta: { title: '用户列表' }
      },
      {
        path: 'runners',
        name: 'RunnerAudit',
        component: () => import('@/views/users/runners.vue'),
        meta: { title: '跑腿员审核' }
      },
      {
        path: 'faces',
        name: 'FaceManagement',
        component: () => import('@/views/users/faces.vue'),
        meta: { title: '人脸管理' }
      }
    ]
  },
  {
    path: '/orders',
    component: Layout,
    redirect: '/orders/list',
    meta: { title: '订单管理', icon: 'el-icon-s-order' },
    children: [
      {
        path: 'list',
        name: 'OrderList',
        component: () => import('@/views/orders/list.vue'),
        meta: { title: '订单列表' }
      }
    ]
  },
  {
    path: '/locations',
    component: Layout,
    redirect: '/locations/stations',
    meta: { title: '地点管理', icon: 'el-icon-location' },
    children: [
      {
        path: 'stations',
        name: 'StationList',
        component: () => import('@/views/locations/stations.vue'),
        meta: { title: '快递站管理' }
      },
      {
        path: 'dormitories',
        name: 'DormitoryList',
        component: () => import('@/views/locations/dormitories.vue'),
        meta: { title: '宿舍楼管理' }
      }
    ]
  },
  {
    path: '/settings',
    component: Layout,
    redirect: '/settings/price',
    meta: { title: '系统设置', icon: 'el-icon-setting' },
    children: [
      {
        path: 'price',
        name: 'PriceSettings',
        component: () => import('@/views/settings/price.vue'),
        meta: { title: '价格规则' }
      }
    ]
  }
]

const router = new VueRouter({
  mode: 'history',
  base: process.env.BASE_URL,
  routes
})

// 路由守卫
router.beforeEach((to, from, next) => {
  // 设置页面标题
  document.title = to.meta.title ? `${to.meta.title} - 校园快递管理后台` : '校园快递管理后台'
  
  // 检查登录状态
  const token = localStorage.getItem('admin_token')
  
  if (to.path === '/login') {
    // 已登录用户访问登录页，重定向到首页
    if (token) {
      next('/dashboard')
    } else {
      next()
    }
  } else {
    // 未登录用户访问其他页面，重定向到登录页
    if (!token) {
      next({
        path: '/login',
        query: { redirect: to.fullPath }
      })
    } else {
      next()
    }
  }
})

export default router
