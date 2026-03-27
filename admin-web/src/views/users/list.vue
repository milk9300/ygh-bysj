<template>
  <div class="user-list-container">
    <!-- 搜索筛选区域 -->
    <el-card class="filter-card">
      <el-form :inline="true" :model="queryParams" class="filter-form">
        <el-form-item label="搜索">
          <el-input
            v-model="queryParams.search"
            placeholder="昵称/手机号/学号/姓名"
            clearable
            style="width: 200px"
            @keyup.enter.native="handleSearch"
          />
        </el-form-item>
        <el-form-item label="角色">
          <el-select
            v-model="queryParams.role"
            placeholder="全部角色"
            clearable
            style="width: 140px"
          >
            <el-option label="普通用户" :value="0" />
            <el-option label="跑腿员" :value="1" />
            <el-option label="管理员" :value="2" />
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

    <!-- 用户表格 -->
    <el-card class="table-card">
      <el-table
        v-loading="loading"
        :data="userList"
        style="width: 100%"
        border
      >
        <el-table-column prop="id" label="ID" width="80" align="center" />
        <el-table-column label="用户信息" min-width="180">
          <template slot-scope="scope">
            <div class="user-info">
              <el-avatar :size="40" :src="scope.row.avatar || defaultAvatar">
                <i class="el-icon-user"></i>
              </el-avatar>
              <div class="user-detail">
                <p class="nickname">{{ scope.row.nickname || '未设置昵称' }}</p>
                <p class="phone">{{ scope.row.phone || '未绑定手机' }}</p>
              </div>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="真实姓名" width="100" align="center">
          <template slot-scope="scope">
            {{ scope.row.real_name || '-' }}
          </template>
        </el-table-column>
        <el-table-column label="学号" width="120" align="center">
          <template slot-scope="scope">
            {{ scope.row.student_id || '-' }}
          </template>
        </el-table-column>
        <el-table-column label="角色" width="100" align="center">
          <template slot-scope="scope">
            <el-tag :type="getRoleType(scope.row.role)" size="small">
              {{ scope.row.role_display }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="宿舍" width="140" align="center">
          <template slot-scope="scope">
            <span v-if="scope.row.dormitory_name">
              {{ scope.row.dormitory_name }}
              <span v-if="scope.row.room_number">{{ scope.row.room_number }}</span>
            </span>
            <span v-else class="text-muted">未设置</span>
          </template>
        </el-table-column>
        <el-table-column label="信息完整" width="90" align="center">
          <template slot-scope="scope">
            <el-tag :type="scope.row.is_profile_complete ? 'success' : 'warning'" size="small">
              {{ scope.row.is_profile_complete ? '完整' : '不完整' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="80" align="center">
          <template slot-scope="scope">
            <el-tag :type="scope.row.is_active ? 'success' : 'danger'" size="small">
              {{ scope.row.is_active ? '正常' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="注册时间" width="160" align="center">
          <template slot-scope="scope">
            {{ formatTime(scope.row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="100" align="center" fixed="right">
          <template slot-scope="scope">
            <el-button
              type="text"
              size="small"
              @click="handleViewDetail(scope.row)"
            >
              查看详情
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination-wrapper">
        <el-pagination
          background
          layout="total, sizes, prev, pager, next, jumper"
          :total="total"
          :page-size="queryParams.page_size"
          :page-sizes="[10, 20, 50, 100]"
          :current-page="queryParams.page"
          @size-change="handleSizeChange"
          @current-change="handlePageChange"
        />
      </div>
    </el-card>

    <!-- 用户详情弹窗 -->
    <el-dialog
      title="用户详情"
      :visible.sync="detailDialogVisible"
      width="600px"
      :close-on-click-modal="false"
    >
      <div v-if="currentUser" class="user-detail-dialog">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="用户ID">{{ currentUser.id }}</el-descriptions-item>
          <el-descriptions-item label="角色">
            <el-tag :type="getRoleType(currentUser.role)" size="small">
              {{ currentUser.role_display }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="昵称">{{ currentUser.nickname || '-' }}</el-descriptions-item>
          <el-descriptions-item label="手机号">{{ currentUser.phone || '-' }}</el-descriptions-item>
          <el-descriptions-item label="真实姓名">{{ currentUser.real_name || '-' }}</el-descriptions-item>
          <el-descriptions-item label="学号">{{ currentUser.student_id || '-' }}</el-descriptions-item>
          <el-descriptions-item label="宿舍楼">{{ currentUser.dormitory_name || '-' }}</el-descriptions-item>
          <el-descriptions-item label="房间号">{{ currentUser.room_number || '-' }}</el-descriptions-item>
          <el-descriptions-item label="钱包余额">¥{{ currentUser.wallet_balance || '0.00' }}</el-descriptions-item>
          <el-descriptions-item label="账户状态">
            <el-tag :type="currentUser.is_active ? 'success' : 'danger'" size="small">
              {{ currentUser.is_active ? '正常' : '禁用' }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="发布订单数">{{ currentUser.order_count || 0 }}</el-descriptions-item>
          <el-descriptions-item label="配送订单数">{{ currentUser.delivery_count || 0 }}</el-descriptions-item>
          <el-descriptions-item label="注册时间" :span="2">{{ formatTime(currentUser.created_at) }}</el-descriptions-item>
        </el-descriptions>
      </div>
      <span slot="footer" class="dialog-footer">
        <el-button @click="detailDialogVisible = false">关闭</el-button>
      </span>
    </el-dialog>
  </div>
</template>

<script>
import { getUserList, getUserDetail } from '@/api/user'

export default {
  name: 'UserList',
  data() {
    return {
      loading: false,
      userList: [],
      total: 0,
      queryParams: {
        search: '',
        role: '',
        page: 1,
        page_size: 10
      },
      detailDialogVisible: false,
      currentUser: null,
      defaultAvatar: 'data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSI0MCIgaGVpZ2h0PSI0MCIgdmlld0JveD0iMCAwIDQwIDQwIj48cmVjdCB3aWR0aD0iNDAiIGhlaWdodD0iNDAiIGZpbGw9IiNlMGUwZTAiLz48dGV4dCB4PSI1MCUiIHk9IjUwJSIgZG9taW5hbnQtYmFzZWxpbmU9Im1pZGRsZSIgdGV4dC1hbmNob3I9Im1pZGRsZSIgZm9udC1zaXplPSIxNiIgZmlsbD0iIzk5OSI+5L2gPC90ZXh0Pjwvc3ZnPg=='
    }
  },
  created() {
    this.fetchUserList()
  },
  methods: {
    async fetchUserList() {
      this.loading = true
      try {
        const res = await getUserList(this.queryParams)
        if (res.code === 0) {
          this.userList = res.data.results || []
          this.total = res.data.count || 0
        } else {
          this.$message.error(res.message || '获取用户列表失败')
        }
      } catch (error) {
        console.error('获取用户列表失败:', error)
        this.$message.error('获取用户列表失败')
      } finally {
        this.loading = false
      }
    },
    handleSearch() {
      this.queryParams.page = 1
      this.fetchUserList()
    },
    handleReset() {
      this.queryParams = {
        search: '',
        role: '',
        page: 1,
        page_size: 10
      }
      this.fetchUserList()
    },
    handleSizeChange(size) {
      this.queryParams.page_size = size
      this.queryParams.page = 1
      this.fetchUserList()
    },
    handlePageChange(page) {
      this.queryParams.page = page
      this.fetchUserList()
    },
    async handleViewDetail(row) {
      try {
        const res = await getUserDetail(row.id)
        if (res.code === 0) {
          this.currentUser = res.data
          this.detailDialogVisible = true
        } else {
          this.$message.error(res.message || '获取用户详情失败')
        }
      } catch (error) {
        console.error('获取用户详情失败:', error)
        this.$message.error('获取用户详情失败')
      }
    },
    getRoleType(role) {
      const types = {
        0: 'info',
        1: 'success',
        2: 'danger'
      }
      return types[role] || 'info'
    },
    formatTime(time) {
      if (!time) return '-'
      return time.replace('T', ' ').substring(0, 19)
    }
  }
}
</script>

<style lang="scss" scoped>
.user-list-container {
  .filter-card {
    margin-bottom: 20px;
    
    .filter-form {
      margin-bottom: -18px;
    }
  }
  
  .table-card {
    .user-info {
      display: flex;
      align-items: center;
      
      .user-detail {
        margin-left: 12px;
        
        .nickname {
          font-weight: 500;
          color: #303133;
          margin-bottom: 4px;
        }
        
        .phone {
          font-size: 12px;
          color: #909399;
        }
      }
    }
    
    .text-muted {
      color: #C0C4CC;
    }
    
    .pagination-wrapper {
      margin-top: 20px;
      display: flex;
      justify-content: flex-end;
    }
  }
  
  .user-detail-dialog {
    ::v-deep .el-descriptions-item__label {
      width: 100px;
      font-weight: 500;
    }
  }
}
</style>
