# 校园快递代取 - 小程序端

基于 uni-app + Vue2 开发的微信小程序端。

## 项目结构

```
miniprogram/
├── api/                    # API 接口封装
│   ├── index.js           # 统一导出
│   ├── request.js         # 请求封装
│   ├── user.js            # 用户模块 API
│   ├── order.js           # 订单模块 API
│   ├── wallet.js          # 钱包模块 API
│   ├── location.js        # 地点模块 API
│   ├── review.js          # 评价模块 API
│   └── notification.js    # 通知模块 API
├── components/            # 公共组件
├── pages/                 # 页面
│   ├── index/            # 首页
│   ├── login/            # 登录页
│   ├── order/            # 订单相关页面
│   ├── hall/             # 订单大厅
│   ├── wallet/           # 钱包相关页面
│   ├── profile/          # 个人中心
│   ├── runner/           # 跑腿员相关页面
│   ├── review/           # 评价页面
│   └── notifications/    # 通知页面
├── static/               # 静态资源
│   ├── tabbar/          # TabBar 图标
│   └── images/          # 图片资源
├── utils/                # 工具函数
├── App.vue               # 应用入口
├── main.js               # 主入口
├── manifest.json         # 应用配置
├── pages.json            # 页面配置
├── uni.scss              # 全局样式变量
└── package.json          # 项目依赖
```

## 开发环境

- Node.js >= 16
- HBuilderX（推荐）或 VS Code

## 安装依赖

```bash
npm install
```

## 开发运行

### 使用 HBuilderX

1. 使用 HBuilderX 打开项目
2. 点击「运行」->「运行到小程序模拟器」->「微信开发者工具」

### 使用命令行

```bash
npm run dev:mp-weixin
```

然后使用微信开发者工具打开 `dist/dev/mp-weixin` 目录。

## 构建发布

```bash
npm run build:mp-weixin
```

构建产物在 `dist/build/mp-weixin` 目录。

## 配置说明

### 后端 API 地址

修改 `api/request.js` 中的 `BASE_URL`：

```javascript
const BASE_URL = 'http://localhost:8000/api'  // 开发环境
// const BASE_URL = 'https://your-domain.com/api'  // 生产环境
```

### 微信小程序 AppID

修改 `manifest.json` 中的 `mp-weixin.appid`：

```json
{
  "mp-weixin": {
    "appid": "你的小程序AppID"
  }
}
```

## TabBar 图标

请在 `static/tabbar/` 目录放置以下图标文件：

- `home.png` / `home-active.png` - 首页图标
- `hall.png` / `hall-active.png` - 订单大厅图标
- `order.png` / `order-active.png` - 我的订单图标
- `profile.png` / `profile-active.png` - 个人中心图标

图标尺寸建议：81x81 像素，PNG 格式。

## 注意事项

1. 开发时需要在微信开发者工具中关闭「不校验合法域名」选项
2. 正式发布前需要在微信公众平台配置服务器域名
3. 微信登录功能需要配置正确的 AppID 和 AppSecret
