<template>
  <div class="login-container">
    <div class="login-box">
      <div class="login-header">
        <div class="logo-icon">📦</div>
        <h2 class="login-title">校园快递代取平台</h2>
        <p class="login-subtitle">管理后台</p>
      </div>
      
      <el-form 
        ref="loginForm" 
        :model="loginForm" 
        :rules="loginRules" 
        class="login-form"
        @submit.native.prevent
      >
        <el-form-item prop="username">
          <el-input 
            v-model="loginForm.username" 
            placeholder="请输入用户名"
            prefix-icon="el-icon-user"
            clearable
            @keyup.enter.native="focusPassword"
          />
        </el-form-item>
        
        <el-form-item prop="password">
          <el-input 
            ref="passwordInput"
            v-model="loginForm.password" 
            :type="showPassword ? 'text' : 'password'" 
            placeholder="请输入密码"
            prefix-icon="el-icon-lock"
            @keyup.enter.native="handleLogin"
          >
            <i 
              slot="suffix" 
              :class="showPassword ? 'el-icon-view' : 'el-icon-hide'"
              class="password-toggle"
              @click="showPassword = !showPassword"
            />
          </el-input>
        </el-form-item>
        
        <el-form-item class="remember-item">
          <el-checkbox v-model="rememberUsername">记住用户名</el-checkbox>
        </el-form-item>
        
        <el-form-item>
          <el-button 
            type="primary" 
            :loading="loading" 
            class="login-btn"
            @click="handleLogin"
          >
            {{ loading ? '登录中...' : '登 录' }}
          </el-button>
        </el-form-item>
      </el-form>
      
      <div class="login-footer">
        <p>© 2024 校园快递代取平台</p>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'Login',
  data() {
    return {
      loginForm: {
        username: '',
        password: ''
      },
      loginRules: {
        username: [
          { required: true, message: '请输入用户名', trigger: 'blur' },
          { min: 2, max: 20, message: '用户名长度在 2 到 20 个字符', trigger: 'blur' }
        ],
        password: [
          { required: true, message: '请输入密码', trigger: 'blur' },
          { min: 6, max: 20, message: '密码长度在 6 到 20 个字符', trigger: 'blur' }
        ]
      },
      loading: false,
      showPassword: false,
      rememberUsername: false
    }
  },
  created() {
    // 从本地存储读取记住的用户名
    this.loadRememberedUsername()
  },
  methods: {
    // 加载记住的用户名
    loadRememberedUsername() {
      const rememberedUsername = localStorage.getItem('admin_remembered_username')
      if (rememberedUsername) {
        this.loginForm.username = rememberedUsername
        this.rememberUsername = true
      }
    },
    
    // 保存或清除记住的用户名
    saveRememberedUsername() {
      if (this.rememberUsername) {
        localStorage.setItem('admin_remembered_username', this.loginForm.username)
      } else {
        localStorage.removeItem('admin_remembered_username')
      }
    },
    
    // 聚焦密码输入框
    focusPassword() {
      this.$refs.passwordInput.focus()
    },
    
    // 处理登录
    handleLogin() {
      this.$refs.loginForm.validate(async valid => {
        if (!valid) return
        
        this.loading = true
        try {
          await this.$store.dispatch('user/login', this.loginForm)
          
          // 保存记住的用户名
          this.saveRememberedUsername()
          
          this.$message.success('登录成功')
          
          // 跳转到目标页面或首页
          const redirect = this.$route.query.redirect || '/dashboard'
          this.$router.push(redirect)
        } catch (error) {
          this.$message.error(error.message || '登录失败，请检查用户名和密码')
        } finally {
          this.loading = false
        }
      })
    }
  }
}
</script>

<style lang="scss" scoped>
.login-container {
  height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  position: relative;
  overflow: hidden;
  
  &::before {
    content: '';
    position: absolute;
    top: -50%;
    left: -50%;
    width: 200%;
    height: 200%;
    background: radial-gradient(circle, rgba(255,255,255,0.1) 0%, transparent 60%);
    animation: rotate 30s linear infinite;
  }
}

@keyframes rotate {
  from {
    transform: rotate(0deg);
  }
  to {
    transform: rotate(360deg);
  }
}

.login-box {
  width: 400px;
  padding: 40px;
  background-color: #fff;
  border-radius: 12px;
  box-shadow: 0 15px 50px rgba(0, 0, 0, 0.25);
  position: relative;
  z-index: 1;
}

.login-header {
  text-align: center;
  margin-bottom: 30px;
  
  .logo-icon {
    font-size: 48px;
    margin-bottom: 12px;
  }
}

.login-title {
  font-size: 24px;
  color: #303133;
  margin-bottom: 8px;
  font-weight: 600;
}

.login-subtitle {
  font-size: 14px;
  color: #909399;
  margin: 0;
}

.login-form {
  .el-form-item {
    margin-bottom: 24px;
  }
  
  .el-input {
    height: 44px;
    
    ::v-deep input {
      height: 44px;
      border-radius: 6px;
    }
    
    ::v-deep .el-input__prefix {
      left: 12px;
    }
    
    ::v-deep .el-input__inner {
      padding-left: 40px;
    }
  }
  
  .password-toggle {
    cursor: pointer;
    color: #909399;
    padding: 0 8px;
    
    &:hover {
      color: #409EFF;
    }
  }
  
  .remember-item {
    margin-bottom: 20px;
    
    ::v-deep .el-checkbox__label {
      color: #606266;
      font-size: 13px;
    }
  }
}

.login-btn {
  width: 100%;
  height: 44px;
  font-size: 16px;
  border-radius: 6px;
  font-weight: 500;
  letter-spacing: 2px;
}

.login-footer {
  text-align: center;
  margin-top: 24px;
  padding-top: 20px;
  border-top: 1px solid #ebeef5;
  
  p {
    margin: 0;
    font-size: 12px;
    color: #c0c4cc;
  }
}
</style>
