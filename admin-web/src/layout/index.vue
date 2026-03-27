<template>
  <el-container class="layout-container">
    <!-- 侧边栏 -->
    <el-aside :width="isCollapse ? '64px' : '220px'" class="layout-aside">
      <div class="logo" @click="goHome">
        <i class="el-icon-box logo-icon" v-if="isCollapse"></i>
        <template v-else>
          <span class="logo-icon">📦</span>
          <span class="logo-text">快递管理后台</span>
        </template>
      </div>
      <el-menu
        :default-active="activeMenu"
        :collapse="isCollapse"
        :collapse-transition="false"
        :unique-opened="true"
        background-color="#304156"
        text-color="#bfcbd9"
        active-text-color="#ffffff"
        router
      >
        <el-menu-item index="/dashboard">
          <i class="el-icon-s-data"></i>
          <span slot="title">数据仪表盘</span>
        </el-menu-item>
        
        <el-submenu index="users">
          <template slot="title">
            <i class="el-icon-user"></i>
            <span>用户管理</span>
          </template>
          <el-menu-item index="/users/list">
            <i class="el-icon-document"></i>
            <span>用户列表</span>
          </el-menu-item>
          <el-menu-item index="/users/runners">
            <i class="el-icon-s-check"></i>
            <span>跑腿员审核</span>
          </el-menu-item>
          <el-menu-item index="/users/faces">
            <i class="el-icon-view"></i>
            <span>人脸管理</span>
          </el-menu-item>
        </el-submenu>
        
        <el-submenu index="orders">
          <template slot="title">
            <i class="el-icon-s-order"></i>
            <span>订单管理</span>
          </template>
          <el-menu-item index="/orders/list">
            <i class="el-icon-document"></i>
            <span>订单列表</span>
          </el-menu-item>
        </el-submenu>
        
        <el-submenu index="locations">
          <template slot="title">
            <i class="el-icon-location"></i>
            <span>地点管理</span>
          </template>
          <el-menu-item index="/locations/stations">
            <i class="el-icon-office-building"></i>
            <span>快递站管理</span>
          </el-menu-item>
          <el-menu-item index="/locations/dormitories">
            <i class="el-icon-house"></i>
            <span>宿舍楼管理</span>
          </el-menu-item>
        </el-submenu>
        
        <el-submenu index="settings">
          <template slot="title">
            <i class="el-icon-setting"></i>
            <span>系统设置</span>
          </template>
          <el-menu-item index="/settings/price">
            <i class="el-icon-money"></i>
            <span>价格规则</span>
          </el-menu-item>
        </el-submenu>
      </el-menu>
    </el-aside>
    
    <el-container class="main-container">
      <!-- 顶部导航 -->
      <el-header class="layout-header">
        <div class="header-left">
          <i 
            :class="isCollapse ? 'el-icon-s-unfold' : 'el-icon-s-fold'" 
            class="collapse-btn"
            @click="toggleCollapse"
          ></i>
          <el-breadcrumb separator="/" class="breadcrumb">
            <el-breadcrumb-item :to="{ path: '/dashboard' }">
              <i class="el-icon-s-home"></i> 首页
            </el-breadcrumb-item>
            <el-breadcrumb-item v-for="(item, index) in breadcrumbList" :key="index">
              {{ item.meta.title }}
            </el-breadcrumb-item>
          </el-breadcrumb>
        </div>
        <div class="header-right">
          <!-- 全屏切换 -->
          <el-tooltip :content="isFullscreen ? '退出全屏' : '全屏'" placement="bottom">
            <i 
              :class="isFullscreen ? 'el-icon-copy-document' : 'el-icon-full-screen'"
              class="header-icon"
              @click="toggleFullscreen"
            ></i>
          </el-tooltip>
          
          <!-- 用户下拉菜单 -->
          <el-dropdown @command="handleCommand" trigger="click">
            <span class="user-dropdown">
              <el-avatar :size="32" icon="el-icon-user-solid" class="user-avatar"></el-avatar>
              <span class="user-name">{{ adminName }}</span>
              <i class="el-icon-arrow-down"></i>
            </span>
            <el-dropdown-menu slot="dropdown">
              <el-dropdown-item command="profile" disabled>
                <i class="el-icon-user"></i> 个人信息
              </el-dropdown-item>
              <el-dropdown-item divided command="logout">
                <i class="el-icon-switch-button"></i> 退出登录
              </el-dropdown-item>
            </el-dropdown-menu>
          </el-dropdown>
        </div>
      </el-header>
      
      <!-- 主内容区 -->
      <el-main class="layout-main">
        <transition name="fade-transform" mode="out-in">
          <router-view :key="$route.path" />
        </transition>
      </el-main>
      
      <!-- 页脚 -->
      <el-footer class="layout-footer" height="40px">
        <span>© 2024 校园快递代取平台 - 管理后台</span>
      </el-footer>
    </el-container>
  </el-container>
</template>

<script>
import { mapGetters } from 'vuex'

export default {
  name: 'Layout',
  data() {
    return {
      isCollapse: false,
      isFullscreen: false
    }
  },
  computed: {
    ...mapGetters(['userInfo']),
    
    // 当前激活的菜单
    activeMenu() {
      const { path } = this.$route
      return path
    },
    
    // 面包屑列表
    breadcrumbList() {
      const matched = this.$route.matched.filter(item => item.meta && item.meta.title)
      // 排除首页
      return matched.filter(item => item.path !== '/dashboard' && item.path !== '/')
    },
    
    // 管理员名称
    adminName() {
      if (this.userInfo) {
        return this.userInfo.real_name || this.userInfo.nickname || '管理员'
      }
      return '管理员'
    }
  },
  created() {
    // 获取用户信息
    this.fetchUserInfo()
    // 监听全屏变化
    document.addEventListener('fullscreenchange', this.handleFullscreenChange)
  },
  beforeDestroy() {
    document.removeEventListener('fullscreenchange', this.handleFullscreenChange)
  },
  methods: {
    // 获取用户信息
    async fetchUserInfo() {
      try {
        await this.$store.dispatch('user/getInfo')
      } catch (error) {
        console.error('获取用户信息失败:', error)
      }
    },
    
    // 跳转首页
    goHome() {
      if (this.$route.path !== '/dashboard') {
        this.$router.push('/dashboard')
      }
    },
    
    // 切换侧边栏折叠状态
    toggleCollapse() {
      this.isCollapse = !this.isCollapse
    },
    
    // 切换全屏
    toggleFullscreen() {
      if (!document.fullscreenElement) {
        document.documentElement.requestFullscreen()
      } else {
        document.exitFullscreen()
      }
    },
    
    // 处理全屏状态变化
    handleFullscreenChange() {
      this.isFullscreen = !!document.fullscreenElement
    },
    
    // 处理下拉菜单命令
    handleCommand(command) {
      switch (command) {
        case 'profile':
          // 暂不实现个人信息页面
          break
        case 'logout':
          this.handleLogout()
          break
      }
    },
    
    // 退出登录
    handleLogout() {
      this.$confirm('确定要退出登录吗？', '提示', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }).then(() => {
        this.$store.dispatch('user/logout')
        this.$message.success('已退出登录')
        this.$router.push('/login')
      }).catch(() => {})
    }
  }
}
</script>

<style lang="scss" scoped>
.layout-container {
  height: 100%;
}

.layout-aside {
  background-color: #304156;
  transition: width 0.3s ease;
  overflow: hidden;
  box-shadow: 2px 0 6px rgba(0, 21, 41, 0.35);
  
  .logo {
    height: 60px;
    display: flex;
    align-items: center;
    justify-content: center;
    background-color: #263445;
    color: #fff;
    cursor: pointer;
    transition: all 0.3s;
    
    &:hover {
      background-color: #1f2d3d;
    }
    
    .logo-icon {
      font-size: 24px;
    }
    
    .logo-text {
      font-size: 16px;
      font-weight: 600;
      margin-left: 8px;
      white-space: nowrap;
    }
  }
  
  .el-menu {
    border-right: none;
    
    .el-menu-item,
    .el-submenu__title {
      &:hover {
        background-color: #263445 !important;
      }
    }
    
    .el-menu-item.is-active {
      background-color: #409EFF !important;
      
      &::before {
        content: '';
        position: absolute;
        left: 0;
        top: 0;
        bottom: 0;
        width: 3px;
        background-color: #fff;
      }
    }
  }
}

.main-container {
  display: flex;
  flex-direction: column;
  min-height: 100%;
}

.layout-header {
  background-color: #fff;
  box-shadow: 0 1px 4px rgba(0, 21, 41, 0.08);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
  z-index: 10;
  
  .header-left {
    display: flex;
    align-items: center;
    
    .collapse-btn {
      font-size: 20px;
      cursor: pointer;
      margin-right: 16px;
      padding: 4px;
      border-radius: 4px;
      transition: all 0.3s;
      
      &:hover {
        color: #409EFF;
        background-color: #f5f7fa;
      }
    }
    
    .breadcrumb {
      line-height: 60px;
    }
  }
  
  .header-right {
    display: flex;
    align-items: center;
    
    .header-icon {
      font-size: 18px;
      cursor: pointer;
      padding: 8px;
      margin-right: 12px;
      border-radius: 4px;
      transition: all 0.3s;
      
      &:hover {
        color: #409EFF;
        background-color: #f5f7fa;
      }
    }
    
    .user-dropdown {
      display: flex;
      align-items: center;
      cursor: pointer;
      padding: 4px 8px;
      border-radius: 4px;
      transition: all 0.3s;
      
      &:hover {
        background-color: #f5f7fa;
      }
      
      .user-avatar {
        background-color: #409EFF;
      }
      
      .user-name {
        margin: 0 8px;
        font-size: 14px;
        color: #606266;
        max-width: 100px;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
      }
      
      .el-icon-arrow-down {
        font-size: 12px;
        color: #909399;
      }
    }
  }
}

.layout-main {
  background-color: #f0f2f5;
  padding: 20px;
  flex: 1;
  overflow: auto;
}

.layout-footer {
  background-color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  color: #909399;
  border-top: 1px solid #e8e8e8;
}

// 页面切换动画
.fade-transform-enter-active,
.fade-transform-leave-active {
  transition: all 0.3s;
}

.fade-transform-enter {
  opacity: 0;
  transform: translateX(-20px);
}

.fade-transform-leave-to {
  opacity: 0;
  transform: translateX(20px);
}
</style>
