# 校园快递代取平台 - Web管理端

基于 Vue2 + Element UI 的管理后台系统。

## 技术栈

- Vue 2.6
- Vue Router 3.x
- Vuex 3.x
- Element UI 2.15
- Axios
- Sass

## 项目结构

```
admin-web/
├── public/                 # 静态资源
├── src/
│   ├── api/               # API 接口封装
│   │   ├── request.js     # Axios 实例配置
│   │   ├── user.js        # 用户相关接口
│   │   ├── order.js       # 订单相关接口
│   │   ├── location.js    # 地点相关接口
│   │   └── dashboard.js   # 仪表盘接口
│   ├── assets/            # 静态资源
│   ├── layout/            # 布局组件
│   ├── router/            # 路由配置
│   ├── store/             # Vuex 状态管理
│   ├── styles/            # 全局样式
│   ├── views/             # 页面组件
│   │   ├── login/         # 登录页
│   │   ├── dashboard/     # 仪表盘
│   │   ├── users/         # 用户管理
│   │   ├── orders/        # 订单管理
│   │   ├── locations/     # 地点管理
│   │   └── settings/      # 系统设置
│   ├── App.vue            # 根组件
│   └── main.js            # 入口文件
├── package.json
└── vue.config.js          # Vue CLI 配置
```

## 开发环境

### 安装依赖

```bash
npm install
```

### 启动开发服务器

```bash
npm run dev
```

开发服务器默认运行在 http://localhost:8081

### 构建生产版本

```bash
npm run build
```

## 配置说明

### API 代理

开发环境下，API 请求会代理到后端服务 `http://127.0.0.1:8000`。

可在 `vue.config.js` 中修改代理配置。

### 环境变量

可创建 `.env.development` 和 `.env.production` 文件配置环境变量：

```
VUE_APP_BASE_API=/api
```

## 功能模块

- [x] 项目初始化
- [x] 路由配置
- [x] 布局组件
- [x] API 请求封装
- [ ] 登录功能
- [ ] 数据仪表盘
- [ ] 用户管理
- [ ] 订单管理
- [ ] 地点管理
- [ ] 系统设置
