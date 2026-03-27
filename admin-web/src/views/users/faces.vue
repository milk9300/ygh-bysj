<template>
  <div class="face-list-container">
    <!-- 搜索筛选区域 -->
    <el-card class="filter-card">
      <el-form :inline="true" :model="queryParams" class="filter-form">
        <el-form-item label="搜索">
          <el-input
            v-model="queryParams.search"
            placeholder="昵称/手机号"
            clearable
            style="width: 200px"
            @keyup.enter.native="handleSearch"
          />
        </el-form-item>
        <el-form-item label="绑定状态">
          <el-select
            v-model="queryParams.has_face"
            placeholder="全部"
            clearable
            style="width: 120px"
          >
            <el-option label="已绑定" :value="true" />
            <el-option label="未绑定" :value="false" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" icon="el-icon-search" @click="handleSearch">
            搜索
          </el-button>
          <el-button icon="el-icon-refresh" @click="handleReset">
            重置
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 统计信息 -->
    <el-row :gutter="20" class="stats-row">
      <el-col :span="8">
        <el-card class="stat-card">
          <div class="stat-content">
            <i class="el-icon-user stat-icon" style="color: #409EFF"></i>
            <div class="stat-info">
              <p class="stat-value">{{ stats.total_users }}</p>
              <p class="stat-label">总用户数</p>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card class="stat-card">
          <div class="stat-content">
            <i class="el-icon-success stat-icon" style="color: #67C23A"></i>
            <div class="stat-info">
              <p class="stat-value">{{ stats.bound_users }}</p>
              <p class="stat-label">已绑定人脸</p>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card class="stat-card">
          <div class="stat-content">
            <i class="el-icon-warning stat-icon" style="color: #E6A23C"></i>
            <div class="stat-info">
              <p class="stat-value">{{ stats.unbound_users }}</p>
              <p class="stat-label">未绑定人脸</p>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 人脸列表 -->
    <el-card class="table-card">
      <el-table
        v-loading="loading"
        :data="faceList"
        style="width: 100%"
        border
      >
        <el-table-column prop="user_id" label="用户ID" width="80" align="center" />
        <el-table-column label="用户信息" min-width="180">
          <template slot-scope="scope">
            <div class="user-info">
              <el-avatar :size="40" :src="scope.row.user_avatar">
                <i class="el-icon-user"></i>
              </el-avatar>
              <div class="user-detail">
                <p class="nickname">{{ scope.row.user_nickname }}</p>
                <p class="phone">{{ scope.row.user_phone || '未绑定' }}</p>
              </div>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="人脸照片" width="120" align="center">
          <template slot-scope="scope">
            <el-image
              v-if="scope.row.face_image"
              :src="getImageUrl(scope.row.face_image)"
              :preview-src-list="[getImageUrl(scope.row.face_image)]"
              fit="cover"
              style="width: 60px; height: 60px; border-radius: 4px; cursor: pointer"
            >
              <div slot="error" class="image-slot">
                <i class="el-icon-picture-outline"></i>
              </div>
            </el-image>
            <span v-else class="text-muted">未绑定</span>
          </template>
        </el-table-column>
        <el-table-column label="绑定状态" width="100" align="center">
          <template slot-scope="scope">
            <el-tag :type="scope.row.has_face ? 'success' : 'info'" size="small">
              {{ scope.row.has_face ? '已绑定' : '未绑定' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="绑定时间" width="160" align="center">
          <template slot-scope="scope">
            {{ scope.row.created_at ? formatDate(scope.row.created_at) : '-' }}
          </template>
        </el-table-column>
        <el-table-column label="更新时间" width="160" align="center">
          <template slot-scope="scope">
            {{ scope.row.updated_at ? formatDate(scope.row.updated_at) : '-' }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="120" align="center" fixed="right">
          <template slot-scope="scope">
            <el-button
              v-if="scope.row.has_face"
              type="danger"
              size="mini"
              icon="el-icon-delete"
              @click="handleDelete(scope.row)"
            >
              删除
            </el-button>
            <span v-else class="text-muted">-</span>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <el-pagination
        v-if="total > 0"
        :current-page="queryParams.page"
        :page-sizes="[10, 20, 50, 100]"
        :page-size="queryParams.page_size"
        :total="total"
        layout="total, sizes, prev, pager, next, jumper"
        style="margin-top: 20px; text-align: right"
        @size-change="handleSizeChange"
        @current-change="handlePageChange"
      />
    </el-card>
  </div>
</template>

<script>
import { getUserList } from '@/api/user'
import request from '@/api/request'

export default {
  name: 'FaceList',
  data() {
    return {
      loading: false,
      faceList: [],
      total: 0,
      queryParams: {
        search: '',
        has_face: null,
        page: 1,
        page_size: 10
      },
      stats: {
        total_users: 0,
        bound_users: 0,
        unbound_users: 0
      }
    }
  },
  created() {
    this.loadData()
    this.loadStats()
  },
  methods: {
    async loadData() {
      this.loading = true
      try {
        const params = { ...this.queryParams }
        const res = await getUserList(params)
        
        if (res.code === 0) {
          // 为每个用户添加人脸绑定状态
          this.faceList = res.data.results.map(user => ({
            user_id: user.id,
            user_nickname: user.nickname,
            user_phone: user.phone,
            user_avatar: user.avatar,
            has_face: false, // 默认未绑定，需要从后端获取
            face_image: null,
            created_at: null,
            updated_at: null
          }))
          
          this.total = res.data.count
          
          // 批量查询人脸绑定状态
          await this.loadFaceStatus()
        }
      } catch (error) {
        this.$message.error('加载数据失败')
        console.error(error)
      } finally {
        this.loading = false
      }
    },
    
    async loadFaceStatus() {
      // 为每个用户查询人脸状态
      const promises = this.faceList.map(async (item, index) => {
        try {
          const res = await request.get(`/face-auth/admin/users/${item.user_id}/face/`)
          if (res.code === 0 && res.data) {
            // 使用 $set 确保响应式更新
            this.$set(this.faceList, index, {
              ...item,
              has_face: res.data.has_face || false,
              face_image: res.data.face_image || null,
              created_at: res.data.created_at || null,
              updated_at: res.data.updated_at || null
            })
          }
        } catch (error) {
          // 忽略单个用户查询失败
          console.error(`查询用户 ${item.user_id} 人脸状态失败:`, error)
        }
      })
      
      // 并行查询所有用户
      await Promise.all(promises)
    },
    
    async loadStats() {
      try {
        const res = await request.get('/face-auth/admin/stats/')
        if (res.code === 0) {
          this.stats = res.data
        }
      } catch (error) {
        console.error('加载统计数据失败:', error)
      }
    },
    
    handleSearch() {
      this.queryParams.page = 1
      this.loadData()
    },
    
    handleReset() {
      this.queryParams = {
        search: '',
        has_face: null,
        page: 1,
        page_size: 10
      }
      this.loadData()
    },
    
    handleSizeChange(size) {
      this.queryParams.page_size = size
      this.queryParams.page = 1
      this.loadData()
    },
    
    handlePageChange(page) {
      this.queryParams.page = page
      this.loadData()
    },
    
    handleDelete(row) {
      this.$confirm(`确定要删除用户 ${row.user_nickname} 的人脸绑定吗？`, '提示', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }).then(async () => {
        try {
          const res = await request.delete(`/face-auth/admin/users/${row.user_id}/face/`)
          if (res.code === 0) {
            this.$message.success('删除成功')
            this.loadData()
            this.loadStats()
          } else {
            this.$message.error(res.message || '删除失败')
          }
        } catch (error) {
          this.$message.error('删除失败')
          console.error(error)
        }
      }).catch(() => {})
    },
    
    getImageUrl(path) {
      if (!path) return ''
      if (path.startsWith('http')) return path
      // 使用环境变量或默认值构建完整 URL
      const baseUrl = process.env.VUE_APP_BASE_API || '/api'
      const serverUrl = baseUrl.replace('/api', '')
      return serverUrl + path
    },
    
    formatDate(dateStr) {
      if (!dateStr) return '-'
      const date = new Date(dateStr)
      return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')} ${String(date.getHours()).padStart(2, '0')}:${String(date.getMinutes()).padStart(2, '0')}`
    }
  }
}
</script>

<style scoped>
.face-list-container {
  padding: 20px;
}

.filter-card {
  margin-bottom: 20px;
}

.stats-row {
  margin-bottom: 20px;
}

.stat-card {
  cursor: default;
}

.stat-content {
  display: flex;
  align-items: center;
}

.stat-icon {
  font-size: 48px;
  margin-right: 20px;
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 32px;
  font-weight: bold;
  margin: 0 0 5px 0;
  color: #303133;
}

.stat-label {
  font-size: 14px;
  color: #909399;
  margin: 0;
}

.user-info {
  display: flex;
  align-items: center;
}

.user-detail {
  margin-left: 12px;
  text-align: left;
}

.nickname {
  margin: 0 0 4px 0;
  font-weight: 500;
  color: #303133;
}

.phone {
  margin: 0;
  font-size: 12px;
  color: #909399;
}

.text-muted {
  color: #909399;
}

.image-slot {
  display: flex;
  justify-content: center;
  align-items: center;
  width: 100%;
  height: 100%;
  background: #f5f7fa;
  color: #909399;
  font-size: 24px;
}
</style>
