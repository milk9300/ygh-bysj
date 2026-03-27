<template>
  <div class="station-list-container">
    <!-- 操作区域 -->
    <el-card class="filter-card">
      <el-row type="flex" justify="space-between" align="middle">
        <el-col :span="12">
          <el-form :inline="true" :model="queryParams" class="filter-form">
            <el-form-item label="搜索">
              <el-input
                v-model="queryParams.search"
                placeholder="站点名称/地址"
                clearable
                style="width: 200px"
                @keyup.enter.native="handleSearch"
              />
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
        </el-col>
        <el-col :span="12" style="text-align: right">
          <el-button type="primary" icon="el-icon-plus" @click="handleAdd">
            新增快递站
          </el-button>
        </el-col>
      </el-row>
    </el-card>

    <!-- 快递站表格 -->
    <el-card class="table-card">
      <el-table
        v-loading="loading"
        :data="stationList"
        style="width: 100%"
        border
      >
        <el-table-column prop="id" label="ID" width="80" align="center" />
        <el-table-column prop="name" label="站点名称" min-width="150" />
        <el-table-column prop="address" label="地址" min-width="200">
          <template slot-scope="scope">
            {{ scope.row.address || '-' }}
          </template>
        </el-table-column>
        <el-table-column label="状态" width="100" align="center">
          <template slot-scope="scope">
            <el-tag :type="scope.row.is_active ? 'success' : 'danger'" size="small">
              {{ scope.row.is_active ? '启用' : '停用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="创建时间" width="160" align="center">
          <template slot-scope="scope">
            {{ formatTime(scope.row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150" align="center" fixed="right">
          <template slot-scope="scope">
            <el-button type="text" size="small" @click="handleEdit(scope.row)">
              编辑
            </el-button>
            <el-button
              type="text"
              size="small"
              :class="scope.row.is_active ? 'text-warning' : 'text-success'"
              @click="handleToggleStatus(scope.row)"
            >
              {{ scope.row.is_active ? '停用' : '启用' }}
            </el-button>
            <el-button
              type="text"
              size="small"
              class="text-danger"
              @click="handleDelete(scope.row)"
            >
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 新增/编辑弹窗 -->
    <el-dialog
      :title="dialogTitle"
      :visible.sync="dialogVisible"
      width="500px"
      :close-on-click-modal="false"
      @close="handleDialogClose"
    >
      <el-form
        ref="stationForm"
        :model="stationForm"
        :rules="formRules"
        label-width="80px"
      >
        <el-form-item label="站点名称" prop="name">
          <el-input v-model="stationForm.name" placeholder="请输入站点名称" />
        </el-form-item>
        <el-form-item label="地址" prop="address">
          <el-input
            v-model="stationForm.address"
            type="textarea"
            :rows="2"
            placeholder="请输入详细地址"
          />
        </el-form-item>
        <el-form-item label="状态" prop="is_active">
          <el-switch
            v-model="stationForm.is_active"
            active-text="启用"
            inactive-text="停用"
          />
        </el-form-item>
      </el-form>
      <span slot="footer" class="dialog-footer">
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="handleSubmit">
          确定
        </el-button>
      </span>
    </el-dialog>
  </div>
</template>

<script>
import {
  getStationList,
  createStation,
  updateStation,
  deleteStation
} from '@/api/location'

export default {
  name: 'StationList',
  data() {
    return {
      loading: false,
      submitLoading: false,
      stationList: [],
      queryParams: {
        search: ''
      },
      dialogVisible: false,
      dialogType: 'add',
      stationForm: {
        id: null,
        name: '',
        address: '',
        is_active: true
      },
      formRules: {
        name: [
          { required: true, message: '请输入站点名称', trigger: 'blur' },
          { min: 2, max: 64, message: '长度在 2 到 64 个字符', trigger: 'blur' }
        ]
      }
    }
  },
  computed: {
    dialogTitle() {
      return this.dialogType === 'add' ? '新增快递站' : '编辑快递站'
    }
  },
  created() {
    this.fetchStationList()
  },
  methods: {
    async fetchStationList() {
      this.loading = true
      try {
        const res = await getStationList(this.queryParams)
        if (res.code === 0) {
          this.stationList = res.data || []
        } else {
          this.$message.error(res.message || '获取快递站列表失败')
        }
      } catch (error) {
        console.error('获取快递站列表失败:', error)
        this.$message.error('获取快递站列表失败')
      } finally {
        this.loading = false
      }
    },
    handleSearch() {
      this.fetchStationList()
    },
    handleReset() {
      this.queryParams = { search: '' }
      this.fetchStationList()
    },
    handleAdd() {
      this.dialogType = 'add'
      this.stationForm = {
        id: null,
        name: '',
        address: '',
        is_active: true
      }
      this.dialogVisible = true
    },
    handleEdit(row) {
      this.dialogType = 'edit'
      this.stationForm = {
        id: row.id,
        name: row.name,
        address: row.address || '',
        is_active: row.is_active
      }
      this.dialogVisible = true
    },
    handleDialogClose() {
      this.$refs.stationForm && this.$refs.stationForm.resetFields()
    },
    async handleSubmit() {
      try {
        await this.$refs.stationForm.validate()
      } catch (e) {
        return
      }

      this.submitLoading = true
      try {
        const data = {
          name: this.stationForm.name,
          address: this.stationForm.address,
          is_active: this.stationForm.is_active
        }

        let res
        if (this.dialogType === 'add') {
          res = await createStation(data)
        } else {
          res = await updateStation(this.stationForm.id, data)
        }

        if (res.code === 0) {
          this.$message.success(this.dialogType === 'add' ? '新增成功' : '更新成功')
          this.dialogVisible = false
          this.fetchStationList()
        } else {
          this.$message.error(res.message || '操作失败')
        }
      } catch (error) {
        console.error('操作失败:', error)
        this.$message.error('操作失败')
      } finally {
        this.submitLoading = false
      }
    },
    async handleToggleStatus(row) {
      const action = row.is_active ? '停用' : '启用'
      try {
        await this.$confirm(`确定要${action}该快递站吗？`, '提示', {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        })

        const res = await updateStation(row.id, {
          name: row.name,
          address: row.address,
          is_active: !row.is_active
        })

        if (res.code === 0) {
          this.$message.success(`${action}成功`)
          this.fetchStationList()
        } else {
          this.$message.error(res.message || `${action}失败`)
        }
      } catch (e) {
        if (e !== 'cancel') {
          console.error('操作失败:', e)
        }
      }
    },
    async handleDelete(row) {
      try {
        await this.$confirm('确定要删除该快递站吗？删除后不可恢复。', '警告', {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        })

        const res = await deleteStation(row.id)
        if (res.code === 0) {
          this.$message.success('删除成功')
          this.fetchStationList()
        } else {
          this.$message.error(res.message || '删除失败')
        }
      } catch (e) {
        if (e !== 'cancel') {
          console.error('删除失败:', e)
        }
      }
    },
    formatTime(time) {
      if (!time) return '-'
      return time.replace('T', ' ').substring(0, 19)
    }
  }
}
</script>

<style lang="scss" scoped>
.station-list-container {
  .filter-card {
    margin-bottom: 20px;

    .filter-form {
      margin-bottom: -18px;
    }
  }

  .table-card {
    .text-warning {
      color: #E6A23C;
    }

    .text-success {
      color: #67C23A;
    }

    .text-danger {
      color: #F56C6C;
    }
  }
}
</style>
