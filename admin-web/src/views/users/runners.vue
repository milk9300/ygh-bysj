<template>
  <div class="runner-audit-container">
    <!-- 筛选区域 -->
    <el-card class="filter-card">
      <el-form :inline="true" :model="queryParams" class="filter-form">
        <el-form-item label="审核状态">
          <el-select
            v-model="queryParams.status"
            placeholder="全部状态"
            clearable
            style="width: 140px"
          >
            <el-option label="待审核" :value="0" />
            <el-option label="已通过" :value="1" />
            <el-option label="已拒绝" :value="2" />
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

    <!-- 申请列表 -->
    <el-card class="table-card">
      <el-table
        v-loading="loading"
        :data="applicationList"
        style="width: 100%"
        border
      >
        <el-table-column prop="id" label="申请ID" width="80" align="center" />
        <el-table-column label="申请人" min-width="160">
          <template slot-scope="scope">
            <div class="user-info">
              <el-avatar :size="36" :src="scope.row.user_avatar || defaultAvatar">
                <i class="el-icon-user"></i>
              </el-avatar>
              <div class="user-detail">
                <p class="nickname">{{ scope.row.user_nickname || '未设置昵称' }}</p>
              </div>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="real_name" label="真实姓名" width="100" align="center" />
        <el-table-column prop="student_id" label="学号" width="120" align="center" />
        <el-table-column prop="phone" label="联系电话" width="120" align="center" />
        <el-table-column label="学生证照片" width="100" align="center">
          <template slot-scope="scope">
            <el-button
              v-if="scope.row.id_card_image_url || scope.row.id_card_image"
              type="text"
              size="small"
              @click="handlePreviewImage(scope.row.id_card_image_url || scope.row.id_card_image)"
            >
              查看图片
            </el-button>
            <span v-else class="text-muted">未上传</span>
          </template>
        </el-table-column>
        <el-table-column label="审核状态" width="100" align="center">
          <template slot-scope="scope">
            <el-tag :type="getStatusType(scope.row.status)" size="small">
              {{ scope.row.status_display }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="申请时间" width="160" align="center">
          <template slot-scope="scope">
            {{ formatTime(scope.row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="160" align="center" fixed="right">
          <template slot-scope="scope">
            <el-button
              type="text"
              size="small"
              @click="handleViewDetail(scope.row)"
            >
              查看详情
            </el-button>
            <el-button
              v-if="scope.row.status === 0"
              type="text"
              size="small"
              style="color: #67C23A"
              @click="handleAudit(scope.row, 'approve')"
            >
              通过
            </el-button>
            <el-button
              v-if="scope.row.status === 0"
              type="text"
              size="small"
              style="color: #F56C6C"
              @click="handleAudit(scope.row, 'reject')"
            >
              拒绝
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

    <!-- 申请详情弹窗 -->
    <el-dialog
      title="申请详情"
      :visible.sync="detailDialogVisible"
      width="600px"
      :close-on-click-modal="false"
    >
      <div v-if="currentApplication" class="application-detail">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="申请ID">{{ currentApplication.id }}</el-descriptions-item>
          <el-descriptions-item label="审核状态">
            <el-tag :type="getStatusType(currentApplication.status)" size="small">
              {{ currentApplication.status_display }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="申请人昵称">{{ currentApplication.user_nickname || '-' }}</el-descriptions-item>
          <el-descriptions-item label="真实姓名">{{ currentApplication.real_name }}</el-descriptions-item>
          <el-descriptions-item label="学号">{{ currentApplication.student_id }}</el-descriptions-item>
          <el-descriptions-item label="联系电话">{{ currentApplication.phone }}</el-descriptions-item>
          <el-descriptions-item label="申请时间" :span="2">{{ formatTime(currentApplication.created_at) }}</el-descriptions-item>
          <el-descriptions-item v-if="currentApplication.status !== 0" label="审核时间" :span="2">
            {{ formatTime(currentApplication.reviewed_at) }}
          </el-descriptions-item>
          <el-descriptions-item v-if="currentApplication.status !== 0" label="审核人" :span="2">
            {{ currentApplication.reviewed_by_name || '-' }}
          </el-descriptions-item>
          <el-descriptions-item v-if="currentApplication.status === 2" label="拒绝原因" :span="2">
            {{ currentApplication.reject_reason || '-' }}
          </el-descriptions-item>
        </el-descriptions>
        
        <!-- 学生证照片 -->
        <div v-if="currentApplication.id_card_image_url || currentApplication.id_card_image" class="id-card-section">
          <p class="section-title">学生证照片</p>
          <el-image
            :src="currentApplication.id_card_image_url || currentApplication.id_card_image"
            :preview-src-list="[currentApplication.id_card_image_url || currentApplication.id_card_image]"
            fit="contain"
            class="id-card-image"
          >
            <div slot="error" class="image-error">
              <i class="el-icon-picture-outline"></i>
              <span>图片加载失败（可能是旧数据，请让用户重新提交申请）</span>
            </div>
          </el-image>
        </div>
      </div>
      <span slot="footer" class="dialog-footer">
        <el-button @click="detailDialogVisible = false">关闭</el-button>
        <template v-if="currentApplication && currentApplication.status === 0">
          <el-button type="success" @click="handleAudit(currentApplication, 'approve')">
            通过申请
          </el-button>
          <el-button type="danger" @click="handleAudit(currentApplication, 'reject')">
            拒绝申请
          </el-button>
        </template>
      </span>
    </el-dialog>

    <!-- 拒绝原因弹窗 -->
    <el-dialog
      title="拒绝申请"
      :visible.sync="rejectDialogVisible"
      width="500px"
      :close-on-click-modal="false"
    >
      <el-form :model="rejectForm" :rules="rejectRules" ref="rejectForm" label-width="100px">
        <el-form-item label="拒绝原因" prop="reject_reason">
          <el-input
            v-model="rejectForm.reject_reason"
            type="textarea"
            :rows="4"
            placeholder="请输入拒绝原因，将通知申请人"
          />
        </el-form-item>
      </el-form>
      <span slot="footer" class="dialog-footer">
        <el-button @click="rejectDialogVisible = false">取消</el-button>
        <el-button type="danger" :loading="auditLoading" @click="confirmReject">
          确认拒绝
        </el-button>
      </span>
    </el-dialog>

    <!-- 图片预览弹窗 -->
    <el-dialog
      title="学生证照片"
      :visible.sync="imagePreviewVisible"
      width="600px"
    >
      <div class="image-preview-wrapper">
        <el-image
          :src="previewImageUrl"
          fit="contain"
          class="preview-image"
        />
      </div>
    </el-dialog>
  </div>
</template>

<script>
import { getRunnerApplications, auditRunnerApplication } from '@/api/user'

export default {
  name: 'RunnerAudit',
  data() {
    return {
      loading: false,
      auditLoading: false,
      applicationList: [],
      total: 0,
      queryParams: {
        status: '',
        page: 1,
        page_size: 10
      },
      detailDialogVisible: false,
      currentApplication: null,
      rejectDialogVisible: false,
      rejectForm: {
        reject_reason: ''
      },
      rejectRules: {
        reject_reason: [
          { required: true, message: '请输入拒绝原因', trigger: 'blur' },
          { min: 2, max: 200, message: '拒绝原因长度在 2 到 200 个字符', trigger: 'blur' }
        ]
      },
      pendingRejectApplication: null,
      imagePreviewVisible: false,
      previewImageUrl: '',
      defaultAvatar: 'data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSI0MCIgaGVpZ2h0PSI0MCIgdmlld0JveD0iMCAwIDQwIDQwIj48cmVjdCB3aWR0aD0iNDAiIGhlaWdodD0iNDAiIGZpbGw9IiNlMGUwZTAiLz48dGV4dCB4PSI1MCUiIHk9IjUwJSIgZG9taW5hbnQtYmFzZWxpbmU9Im1pZGRsZSIgdGV4dC1hbmNob3I9Im1pZGRsZSIgZm9udC1zaXplPSIxNiIgZmlsbD0iIzk5OSI+5L2gPC90ZXh0Pjwvc3ZnPg=='
    }
  },
  created() {
    this.fetchApplicationList()
  },
  methods: {
    async fetchApplicationList() {
      this.loading = true
      try {
        const res = await getRunnerApplications(this.queryParams)
        if (res.code === 0) {
          this.applicationList = res.data.results || []
          this.total = res.data.count || 0
        } else {
          this.$message.error(res.message || '获取申请列表失败')
        }
      } catch (error) {
        console.error('获取申请列表失败:', error)
        this.$message.error('获取申请列表失败')
      } finally {
        this.loading = false
      }
    },
    handleSearch() {
      this.queryParams.page = 1
      this.fetchApplicationList()
    },
    handleReset() {
      this.queryParams = {
        status: '',
        page: 1,
        page_size: 10
      }
      this.fetchApplicationList()
    },
    handleSizeChange(size) {
      this.queryParams.page_size = size
      this.queryParams.page = 1
      this.fetchApplicationList()
    },
    handlePageChange(page) {
      this.queryParams.page = page
      this.fetchApplicationList()
    },
    handleViewDetail(row) {
      this.currentApplication = row
      this.detailDialogVisible = true
    },
    handlePreviewImage(url) {
      this.previewImageUrl = url
      this.imagePreviewVisible = true
    },
    handleAudit(application, action) {
      if (action === 'approve') {
        this.$confirm('确定通过该跑腿员申请吗？通过后用户将升级为跑腿员。', '确认通过', {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'success'
        }).then(() => {
          this.doAudit(application, 'approve')
        }).catch(() => {})
      } else {
        this.pendingRejectApplication = application
        this.rejectForm.reject_reason = ''
        this.rejectDialogVisible = true
      }
    },
    confirmReject() {
      this.$refs.rejectForm.validate(valid => {
        if (valid) {
          this.doAudit(this.pendingRejectApplication, 'reject', this.rejectForm.reject_reason)
        }
      })
    },
    async doAudit(application, action, rejectReason = '') {
      this.auditLoading = true
      try {
        const data = { action }
        if (action === 'reject') {
          data.reject_reason = rejectReason
        }
        const res = await auditRunnerApplication(application.id, data)
        if (res.code === 0) {
          this.$message.success(action === 'approve' ? '申请已通过' : '申请已拒绝')
          this.rejectDialogVisible = false
          this.detailDialogVisible = false
          this.fetchApplicationList()
        } else {
          this.$message.error(res.message || '操作失败')
        }
      } catch (error) {
        console.error('审核操作失败:', error)
        this.$message.error('操作失败')
      } finally {
        this.auditLoading = false
      }
    },
    getStatusType(status) {
      const types = {
        0: 'warning',
        1: 'success',
        2: 'danger'
      }
      return types[status] || 'info'
    },
    formatTime(time) {
      if (!time) return '-'
      return time.replace('T', ' ').substring(0, 19)
    }
  }
}
</script>

<style lang="scss" scoped>
.runner-audit-container {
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
        margin-left: 10px;
        
        .nickname {
          font-weight: 500;
          color: #303133;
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
  
  .application-detail {
    .id-card-section {
      margin-top: 20px;
      
      .section-title {
        font-weight: 500;
        color: #303133;
        margin-bottom: 12px;
      }
      
      .id-card-image {
        width: 100%;
        max-height: 300px;
        border: 1px solid #EBEEF5;
        border-radius: 4px;
      }
    }
    
    ::v-deep .el-descriptions-item__label {
      width: 100px;
      font-weight: 500;
    }
  }
  
  .image-preview-wrapper {
    text-align: center;
    
    .preview-image {
      max-width: 100%;
      max-height: 500px;
    }
  }
}
</style>
